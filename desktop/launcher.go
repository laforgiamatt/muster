package main
import("os";"os/exec";"path/filepath";"runtime";"time")
func main(){
 self,err:=os.Executable();if err!=nil{panic(err)}
 base:=filepath.Dir(self)
 root:=filepath.Join(base,"Resources")
 py:=filepath.Join(root,"runtime","pythonw.exe")
 if runtime.GOOS=="darwin"{
  root=filepath.Join(base,"..","Resources")
  py=filepath.Join(root,"runtime","bin","python3.12")
 }
 logdir,_:=os.UserCacheDir()
 logdir=filepath.Join(logdir,"Muster")
 os.MkdirAll(logdir,0700)
 logpath:=filepath.Join(logdir,"startup.log")
 log,_:=os.Create(logpath)
 args:=[]string{"-I","-B",filepath.Join(root,"run.py")}
 if len(os.Args)>1 && os.Args[1]=="--test"{args=append(args,"--test")}
 proc:=exec.Command(py,args...)
 proc.Dir=root
 proc.Stdout=log;proc.Stderr=log
 if e:=proc.Run();e!=nil{
  if log!=nil{log.WriteString(time.Now().String()+" "+e.Error());log.Close()}
  if len(args)==3{
   if runtime.GOOS=="windows"{exec.Command("notepad.exe",logpath).Start()}else{exec.Command("/usr/bin/open","-t",logpath).Start()}
  }
  os.Exit(1)
 }
}
