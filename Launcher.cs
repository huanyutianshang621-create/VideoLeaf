using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
class VideoLeaf {
 [STAThread] static void Main(){
  var dir=AppDomain.CurrentDomain.BaseDirectory;
  try{
   Process.Start(new ProcessStartInfo(Path.Combine(dir,@".venv\Scripts\pythonw.exe"),"-X utf8 app.py"+(Application.ExecutablePath.EndsWith("Browser.exe")?" --browser":"")){WorkingDirectory=dir,UseShellExecute=false,CreateNoWindow=true});
  }catch(Exception ex){MessageBox.Show(ex.Message,"VideoLeaf");}
 }
}
