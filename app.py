TITLE='MediaForge'
SUBTITLE='Media toolkit · local processing'
ACCENT='#c9a6ff'
import argparse, json, threading, queue
from pathlib import Path
from engine import TOOLS, run


def main():
    parser=argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--list",action="store_true",help="List operations and fields")
    parser.add_argument("--tool",choices=list(TOOLS))
    parser.add_argument("--options",default="{}",help="JSON object of tool fields")
    args=parser.parse_args()
    if args.list:
        print(json.dumps(TOOLS,indent=2)); return
    if args.tool:
        opts=json.loads(args.options)
        if not isinstance(opts,dict): parser.error("Options must be an object")
        try: print(json.dumps(run(args.tool,opts),indent=2,ensure_ascii=False))
        except Exception as e: parser.exit(1,f"Error: {e}\n")
        return
    gui()


def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog
    root=tk.Tk();root.title(TITLE);root.geometry("1050x720");root.minsize(750,520);root.configure(bg="#101824")
    style=ttk.Style(root);style.theme_use("clam")
    style.configure("TFrame",background="#101824");style.configure("TLabel",background="#101824",foreground="#e1edf9",font=("Arial",11));style.configure("Title.TLabel",font=("Arial",25,"bold"),foreground=ACCENT)
    style.configure("TButton",background="#22334a",foreground="#f3f7ff",padding=8);style.map("TButton",background=[("active","#36516b")]);style.configure("TEntry",fieldbackground="#f5f7fb")
    main=ttk.Frame(root,padding=20);main.pack(fill="both",expand=True)
    ttk.Label(main,text=TITLE,style="Title.TLabel").pack(anchor="w");ttk.Label(main,text=SUBTITLE).pack(anchor="w",pady=(0,16))
    area=ttk.Frame(main);area.pack(fill="both",expand=True);nav=ttk.Frame(area);nav.pack(side="left",fill="y",padx=(0,18));body=ttk.Frame(area);body.pack(side="left",fill="both",expand=True)
    fields=ttk.Frame(body);fields.pack(fill="x");status=tk.StringVar(value="Choose a tool");ttk.Label(body,textvariable=status,wraplength=680).pack(anchor="w",pady=8)
    output=tk.Text(body,bg="#0b111c",fg="#dce9f5",insertbackground="white",wrap="word",font=("Consolas",10),relief="flat");output.pack(fill="both",expand=True)
    pending=queue.Queue();active={"busy":False,"tool":None}; entries={}
    def display(text): output.delete("1.0","end");output.insert("1.0",text)
    def open_tool(key):
        if active["busy"]:return
        active["tool"]=key;entries.clear()
        for widget in fields.winfo_children():widget.destroy()
        name,desc,params=TOOLS[key];ttk.Label(fields,text=name,style="Title.TLabel").pack(anchor="w");ttk.Label(fields,text=desc,wraplength=650).pack(anchor="w",pady=(0,10))
        for field,label,default,kind in params:
            row=ttk.Frame(fields);row.pack(fill="x",pady=3);ttk.Label(row,text=label,width=25).pack(side="left");v=tk.StringVar(value=default);entries[field]=v;ttk.Entry(row,textvariable=v).pack(side="left",fill="x",expand=True)
            if kind in ("file","folder","save"):
                def choose(v=v,kind=kind):
                    value=(filedialog.askopenfilename() if kind=="file" else filedialog.askdirectory() if kind=="folder" else filedialog.asksaveasfilename())
                    if value:v.set(value)
                ttk.Button(row,text="Browse",command=choose).pack(side="left",padx=5)
        ttk.Button(fields,text="Run",command=start).pack(anchor="w",pady=9);status.set("Ready");display("")
    def start():
        if active["busy"]:return
        active["busy"]=True;status.set("Running…");opts={k:v.get() for k,v in entries.items()};key=active["tool"]
        def worker():
            try:pending.put((True,json.dumps(run(key,opts),indent=2,ensure_ascii=False)))
            except Exception as e:pending.put((False,str(e)))
        threading.Thread(target=worker,daemon=True).start()
    def poll():
        try:
            ok,value=pending.get_nowait();active["busy"]=False;status.set("Complete" if ok else "Error");display(value)
        except queue.Empty:pass
        root.after(100,poll)
    for key,(name,_,__) in TOOLS.items():ttk.Button(nav,text=name,command=lambda k=key:open_tool(k)).pack(fill="x",pady=3)
    open_tool(next(iter(TOOLS)));poll();root.mainloop()

if __name__=="__main__":main()
