<#
  DEV-MODE · I01 · Inventario de hardware en SOLO LECTURA (Windows).
  No modifica nada: solo consultas CIM, registro (lectura), Storage, PnP, powercfg /list,
  systeminfo y nvidia-smi --query. Lo que exige administrador se registra como
  "requiere_admin" en lugar de inventarse.
  Uso: powershell -NoProfile -ExecutionPolicy Bypass -File inventario_hw.ps1 -Salida <ruta.json>
#>
param([Parameter(Mandatory = $true)][string]$Salida)

$ErrorActionPreference = 'Stop'
$inv = [ordered]@{ esquema = 'dev-mode/inventario-hw/1'; tomado = (Get-Date).ToString('o') }

function Seccion([string]$nombre, [scriptblock]$bloque) {
    try { $script:inv[$nombre] = & $bloque }
    catch { $script:inv[$nombre] = [ordered]@{ error = $_.Exception.Message } }
}

Seccion 'sistema' {
    $cs = Get-CimInstance Win32_ComputerSystem
    $os = Get-CimInstance Win32_OperatingSystem
    $bb = Get-CimInstance Win32_BaseBoard
    $bios = Get-CimInstance Win32_BIOS
    [ordered]@{
        fabricante = $cs.Manufacturer; modelo = $cs.Model
        placa = "$($bb.Manufacturer) $($bb.Product) $($bb.Version)"
        bios = "$($bios.Manufacturer) $($bios.SMBIOSBIOSVersion) $($bios.ReleaseDate)"
        so = "$($os.Caption) $($os.Version) build $($os.BuildNumber)"; instalado = $os.InstallDate
        hipervisor_presente = $cs.HypervisorPresent
        ram_total_gib = [math]::Round($cs.TotalPhysicalMemory / 1GB, 2)
        ram_libre_gib = [math]::Round($os.FreePhysicalMemory * 1KB / 1GB, 2)
        # La clave SecureBoot\State solo existe en arranque UEFI; un disco de arranque GPT con
        # partición de sistema EFI lo confirma. Sin ninguna de las dos señales: desconocido.
        firmware = if ((Test-Path 'HKLM:\SYSTEM\CurrentControlSet\Control\SecureBoot\State') -and
                       (Get-Disk | Where-Object { $_.IsBoot -and "$($_.PartitionStyle)" -eq 'GPT' })) { 'UEFI (deducido: clave SecureBoot\State y disco de arranque GPT)' } else { 'desconocido' }
    }
}

Seccion 'cpu' {
    Get-CimInstance Win32_Processor | ForEach-Object {
        [ordered]@{
            nombre = $_.Name.Trim(); fabricante = $_.Manufacturer; arquitectura = $_.Architecture
            nucleos = $_.NumberOfCores; hilos = $_.NumberOfLogicalProcessors
            mhz_max = $_.MaxClockSpeed; l2_kib = $_.L2CacheSize; l3_kib = $_.L3CacheSize
            virtualizacion_firmware = $_.VirtualizationFirmwareEnabled
            vmx_svm = $_.VMMonitorModeExtensions; slat = $_.SecondLevelAddressTranslationExtensions
        }
    }
}

Seccion 'memoria' {
    $arr = Get-CimInstance Win32_PhysicalMemoryArray
    [ordered]@{
        ranuras = ($arr | Measure-Object MemoryDevices -Sum).Sum
        max_soportada_gib_smbios = [math]::Round((($arr | Measure-Object MaxCapacityEx -Sum).Sum) * 1KB / 1GB, 0)
        modulos = @(Get-CimInstance Win32_PhysicalMemory | ForEach-Object {
            [ordered]@{
                ranura = $_.DeviceLocator; banco = $_.BankLabel; gib = [math]::Round($_.Capacity / 1GB, 0)
                mts_nominal = $_.Speed; mts_configurada = $_.ConfiguredClockSpeed
                tipo_smbios = $_.SMBIOSMemoryType; fabricante = $_.Manufacturer; pieza = "$($_.PartNumber)".Trim()
            }
        })
    }
}

Seccion 'gpu' {
    $cim = @(Get-CimInstance Win32_VideoController | ForEach-Object {
        [ordered]@{ nombre = $_.Name; driver = $_.DriverVersion; pnp = $_.PNPDeviceID }
    })
    $smi = $null
    $exe = (Get-Command nvidia-smi -ErrorAction SilentlyContinue).Source
    if ($exe) {
        $campos = 'name,driver_version,memory.total,memory.used,pcie.link.gen.max,pcie.link.gen.current,pcie.link.width.max,pcie.link.width.current,power.limit,power.default_limit,power.max_limit,temperature.gpu,clocks.max.sm,clocks.max.mem,compute_cap,vbios_version,persistence_mode,pstate,fan.speed'
        $linea = & $exe "--query-gpu=$campos" --format=csv,noheader,nounits 2>&1 | Out-String
        $cab = (& $exe 2>&1 | Out-String) -split "`n" | Where-Object { $_ -match 'CUDA Version' } | Select-Object -First 1
        $smi = [ordered]@{ campos = $campos; valores = $linea.Trim(); cabecera = "$cab".Trim() }
    }
    [ordered]@{ controladores = $cim; nvidia_smi = $smi }
}

Seccion 'discos' {
    [ordered]@{
        fisicos = @(Get-PhysicalDisk | ForEach-Object {
            [ordered]@{
                id = $_.DeviceId; modelo = $_.FriendlyName; medio = "$($_.MediaType)"; bus = "$($_.BusType)"
                gib = [math]::Round($_.Size / 1GB, 0); firmware = $_.FirmwareVersion; salud = "$($_.HealthStatus)"
                sector_fisico = $_.PhysicalSectorSize; sector_logico = $_.LogicalSectorSize
            }
        })
        discos = @(Get-Disk | ForEach-Object {
            [ordered]@{ numero = $_.Number; modelo = $_.FriendlyName; estilo = "$($_.PartitionStyle)"; arranque = $_.IsBoot; sistema = $_.IsSystem; gib = [math]::Round($_.Size / 1GB, 0) }
        })
        particiones = @(Get-Partition | ForEach-Object {
            [ordered]@{ disco = $_.DiskNumber; n = $_.PartitionNumber; letra = "$($_.DriveLetter)"; gib = [math]::Round($_.Size / 1GB, 2); tipo = "$($_.Type)"; gpt = $_.GptType }
        })
        volumenes = @(Get-Volume | Where-Object { $_.Size -gt 0 } | ForEach-Object {
            [ordered]@{ letra = "$($_.DriveLetter)"; etiqueta = $_.FileSystemLabel; fs = $_.FileSystem; gib = [math]::Round($_.Size / 1GB, 1); libre_gib = [math]::Round($_.SizeRemaining / 1GB, 1); tipo = "$($_.DriveType)" }
        })
    }
}

Seccion 'cifrado' {
    # Estado de BitLocker sin administrador: propiedad del shell System.Volume.BitLockerProtection
    # (1 activado, 2 desactivado, 3 cifrando, 4 descifrando, 5 suspendido, 6 activado y bloqueado; vacío: no aplicable).
    $shell = New-Object -ComObject Shell.Application
    $bl = @(Get-Volume | Where-Object { $_.DriveLetter } | ForEach-Object {
        $v = $shell.NameSpace("$($_.DriveLetter):").Self.ExtendedProperty('System.Volume.BitLockerProtection')
        [ordered]@{ letra = "$($_.DriveLetter)"; bitlocker_protection = $v }
    })
    # EFS: solo el atributo de la raíz de la custodia (metadato); no se abre su contenido.
    $efs = foreach ($ruta in @('D:\DW-Forge-Custodia')) {
        if (Test-Path -LiteralPath $ruta) {
            $it = Get-Item -LiteralPath $ruta -Force
            [ordered]@{ ruta = $ruta; atributos = "$($it.Attributes)"; cifrado_efs = [bool]($it.Attributes -band [IO.FileAttributes]::Encrypted) }
        } else { [ordered]@{ ruta = $ruta; existe = $false } }
    }
    $sb = $null
    try { $sb = (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\SecureBoot\State').UEFISecureBootEnabled } catch { $sb = 'desconocido' }
    $tpm = 'requiere_admin'
    try { $t = Get-CimInstance -Namespace root\cimv2\security\microsofttpm -ClassName Win32_Tpm; $tpm = [ordered]@{ activado = $t.IsEnabled_InitialValue; version = $t.SpecVersion; fabricante = $t.ManufacturerIdTxt } } catch { }
    [ordered]@{ bitlocker = $bl; efs = @($efs); secure_boot = $sb; tpm = $tpm }
}

Seccion 'perifericos' {
    $clases = 'Net', 'Bluetooth', 'MEDIA', 'AudioEndpoint', 'USB', 'Monitor', 'HIDClass', 'Camera', 'Image'
    @(Get-PnpDevice -PresentOnly | Where-Object { $clases -contains $_.Class } | ForEach-Object {
        $hw = (Get-PnpDeviceProperty -InstanceId $_.InstanceId -KeyName 'DEVPKEY_Device_HardwareIds' -ErrorAction SilentlyContinue).Data | Select-Object -First 1
        [ordered]@{ clase = $_.Class; nombre = $_.FriendlyName; estado = "$($_.Status)"; fabricante = $_.Manufacturer; hwid = $hw }
    })
}

Seccion 'red' {
    @(Get-NetAdapter | ForEach-Object {
        [ordered]@{ nombre = $_.Name; descripcion = $_.InterfaceDescription; estado = "$($_.Status)"; velocidad = $_.LinkSpeed; medio = "$($_.PhysicalMediaType)"; driver = "$($_.DriverProvider) $($_.DriverVersion)"; virtual = $_.Virtual }
    })
}

Seccion 'energia' {
    [ordered]@{ esquemas = @(powercfg /list | Where-Object { $_ -match 'GUID' } | ForEach-Object { $_.Trim() }) }
}

Seccion 'virtualizacion' {
    $si = systeminfo /fo csv | ConvertFrom-Csv
    $props = $si.PSObject.Properties | Where-Object { $_.Name -match 'Hyper-V|hipervisor|hypervisor|Virtualiz|VBS|Seguridad basada' }
    $vbs = 'desconocido'
    try {
        $d = Get-CimInstance -Namespace root\Microsoft\Windows\DeviceGuard -ClassName Win32_DeviceGuard
        $vbs = [ordered]@{ estado_vbs = $d.VirtualizationBasedSecurityStatus; servicios = @($d.SecurityServicesRunning) }
    } catch { }
    [ordered]@{
        systeminfo = @($props | ForEach-Object { [ordered]@{ campo = $_.Name; valor = "$($_.Value)" } })
        vbs = $vbs
        wsl = [bool](Get-Command wsl.exe -ErrorAction SilentlyContinue)
    }
}

Seccion 'termica' {
    $z = 'requiere_admin'
    try { $z = @(Get-CimInstance -Namespace root\wmi -ClassName MSAcpi_ThermalZoneTemperature | ForEach-Object { [ordered]@{ zona = $_.InstanceName; celsius = [math]::Round($_.CurrentTemperature / 10 - 273.15, 1) } }) } catch { }
    [ordered]@{ zonas_acpi = $z; ventiladores_cim = @(Get-CimInstance Win32_Fan -ErrorAction SilentlyContinue | ForEach-Object { $_.Name }) }
}

$dir = Split-Path -Parent $Salida
if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
$inv | ConvertTo-Json -Depth 8 | Out-File -LiteralPath $Salida -Encoding utf8
Write-Output "inventario escrito en $Salida"
