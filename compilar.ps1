Add-Type -AssemblyName System.Drawing
$pic=[Drawing.Image]::FromFile("$pwd\logo.png")
$bmp=New-Object Drawing.Bitmap($pic,256,256)
$stream=New-Object IO.MemoryStream
$bmp.Save($stream,[Drawing.Imaging.ImageFormat]::Png)
$writer=New-Object IO.BinaryWriter([IO.File]::Create("$pwd\Viva.ico"))
$writer.Write([byte[]](0,0,1,0,1,0,0,0,0,0,1,0,32,0))
$writer.Write([int]$stream.Length)
$writer.Write([int]22)
$writer.Write($stream.ToArray())
$writer.Dispose()
$bmp.Dispose()
$pic.Dispose()
& C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe /nologo /platform:x64 /target:winexe /win32icon:Viva.ico '/out:Viva Saúde.exe' Viva.cs
if ($LASTEXITCODE -eq 0) { & 'C:/Program Files/LibreOffice/program/python.exe' pacote.py }
