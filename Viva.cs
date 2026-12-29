using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
class Viva {
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode)]
    static extern bool SetDllDirectory(string path);
    [DllImport("python313.dll", CallingConvention=CallingConvention.Cdecl)]
    static extern int Py_Main(int argc, [In] IntPtr[] argv);
    [STAThread]
    static int Main(string[] args) {
        bool test = args.Length == 1 && args[0] == "--check";
        try {
            string exe = Application.ExecutablePath;
            string lib = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles),"LibreOffice","program");
            string[] homes = Directory.GetDirectories(lib,"python-core-3.13.*");
            if (homes.Length == 0) throw new Exception("Python 3.13 do LibreOffice ausente.");
            string home = homes[0];
            SetDllDirectory(lib);
            Environment.SetEnvironmentVariable("PYTHONHOME",home);
            Environment.SetEnvironmentVariable("PYTHONPATH",String.Join(";",lib,Path.Combine(home,"lib"),Path.Combine(home,"DLLs"),Path.Combine(home,"bin")));
            Environment.SetEnvironmentVariable("PATH",lib+";"+Environment.GetEnvironmentVariable("PATH"));
            string[] cmd = {exe,"-s",exe,test ? "--check" : "--desktop"};
            IntPtr[] argv = Array.ConvertAll(cmd, Marshal.StringToHGlobalUni);
            int code = Py_Main(argv.Length,argv);
            if (code != 0) throw new Exception("Falha ao abrir o aplicativo. Consulte viva-erro.log na pasta do programa.");
            return code;
        } catch(Exception e) {
            if (!test) MessageBox.Show(e.Message,"Viva Saúde");
            return 1;
        }
    }
}
