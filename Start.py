"""Start the personal edition in a browser. Run from a fully extracted folder."""
import sys, os, subprocess, threading, webbrowser, traceback, venv
from pathlib import Path
def main():
    root=Path(__file__).resolve().parent
    os.chdir(root)
    if sys.version_info<(3,11):
        raise RuntimeError('Install Python 3.11 or newer from python.org and try again.')
    try:
        import reportlab,PIL
        if int(reportlab.Version.split('.')[0])<4:raise ImportError()
    except ImportError:
        if '--installed' in sys.argv:raise RuntimeError('Could not load the PDF engine.')
        folder=root/'.muster-env'
        python=folder/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        if not python.exists():venv.create(folder,with_pip=True)
        ready=subprocess.run([str(python),'-c','import reportlab, PIL; assert int(reportlab.Version.split(".")[0])>=4'],capture_output=True)
        if ready.returncode:
            print('Installing ReportLab and Pillow in the local .muster-env folder…')
            subprocess.run([str(python),'-m','pip','install','reportlab>=4.2,<5','Pillow>=10'],check=True)
        subprocess.run([str(python),'-B',str(root/'Start.py'),'--installed',*sys.argv[1:]],check=True)
        return
    sys.path.insert(0,str(root/'src'))
    import app
    address='127.0.0.1'
    for port in range(8765,8785):
        try:
            server=app.ThreadingHTTPServer((address,port),app.Handler)
            break
        except OSError:continue
    else:raise RuntimeError('No free local port available.')
    url='http://%s:%s/'%(address,port)
    print('Muster is running at',url,'Keep this window open. Press Ctrl+C to stop.',flush=True)
    if '--no-browser' not in sys.argv:threading.Timer(1,webbrowser.open,args=[url]).start()
    with server:server.serve_forever()
if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:pass
    except Exception:
        traceback.print_exc()
        if sys.stdin.isatty():input('Press Enter to close.')
        sys.exit(1)
