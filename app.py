"""University Management System — desktop administration interface."""
import argparse
import csv
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from database import Database, TABLES, REPORTS

NAV = [('dashboard','Overview'), ('students','Students'), ('faculty','Faculty'), ('courses','Courses'), ('enrollments','Enrollments & grades'), ('attendance','Attendance'), ('fees','Fees'), ('student_results','Academic report'), ('fee_report','Fee report')]

class App(tk.Tk):
    def __init__(self, db):
        super().__init__()
        self.db, self.current = db, 'dashboard'
        self.title('UniManage | University Management System')
        self.geometry('1170x730'); self.minsize(850, 550)
        self.configure(bg='#f1f5f9')
        style=ttk.Style(self); style.theme_use('clam')
        style.configure('Treeview', rowheight=31, font=('Sans',10), background='white', fieldbackground='white', foreground='#172b42')
        style.configure('Treeview.Heading', font=('Sans',10,'bold'), background='#dce7f1', foreground='#172b42', padding=8)
        style.configure('TButton', padding=8, font=('Sans',10))
        style.configure('TEntry', padding=6)
        sidebar=tk.Frame(self,bg='#10233e',width=220); sidebar.pack(side='left',fill='y'); sidebar.pack_propagate(False)
        tk.Label(sidebar,text='UNIMANAGE',font=('Sans',19,'bold'),bg='#10233e',fg='white').pack(anchor='w',padx=18,pady=(30,3))
        tk.Label(sidebar,text='ACADEMIC ADMINISTRATION',font=('Sans',8),bg='#10233e',fg='#9eb6d0').pack(anchor='w',padx=18,pady=(0,28))
        for key,label in NAV:
            tk.Button(sidebar,text=label,anchor='w',relief='flat',borderwidth=0,bg='#10233e',fg='white',activebackground='#24527a',activeforeground='white',padx=18,pady=11,command=lambda k=key:self.show(k)).pack(fill='x')
        tk.Label(sidebar,text='LOCAL DESKTOP EDITION',bg='#10233e',fg='#9eb6d0',font=('Sans',8)).pack(side='bottom',pady=20)
        self.body=tk.Frame(self,bg='#f1f5f9'); self.body.pack(side='left',fill='both',expand=True,padx=25,pady=25)
        self.protocol('WM_DELETE_WINDOW',self.shutdown); self.show('dashboard')

    def shutdown(self):
        self.db.close(); self.destroy()

    def show(self,key):
        self.current=key
        for child in self.body.winfo_children(): child.destroy()
        label=dict(NAV)[key]
        tk.Label(self.body,text=label,font=('Sans',25,'bold'),fg='#10233e',bg='#f1f5f9').pack(anchor='w')
        if key=='dashboard':
            tk.Label(self.body,text='University activity and financial overview',fg='#52667d',bg='#f1f5f9',font=('Sans',11)).pack(anchor='w',pady=(3,20))
            stats=self.db.summary(); grid=tk.Frame(self.body,bg='#f1f5f9'); grid.pack(fill='x')
            for i,(name,value) in enumerate(stats.items()):
                card=tk.Frame(grid,bg='white',highlightbackground='#dae3ed',highlightthickness=1,padx=18,pady=17)
                card.grid(row=i//3,column=i%3,sticky='nsew',padx=5,pady=5); grid.columnconfigure(i%3,weight=1)
                tk.Label(card,text=name.replace('_',' ').title(),bg='white',fg='#52667d',font=('Sans',10)).pack(anchor='w')
                tk.Label(card,text=f'PKR {value:,}' if name=='outstanding' else str(value),bg='white',fg='#126b8c',font=('Sans',20,'bold')).pack(anchor='w',pady=(5,0))
            tk.Label(self.body,text='Getting started: add students and faculty, then courses, enrollments, attendance and fees.',wraplength=650,justify='left',bg='#f1f5f9',fg='#52667d',font=('Sans',11)).pack(anchor='w',pady=25)
            return
        self.search=tk.StringVar()
        toolbar=tk.Frame(self.body,bg='#f1f5f9'); toolbar.pack(fill='x',pady=18)
        entry=ttk.Entry(toolbar,textvariable=self.search,width=24); entry.pack(side='left'); entry.bind('<Return>',lambda e:self.refresh())
        ttk.Button(toolbar,text='Search',command=self.refresh).pack(side='left',padx=4)
        ttk.Button(toolbar,text='Reset',command=lambda:(self.search.set(''),self.refresh())).pack(side='left')
        if key in TABLES:
            for text,command in [('Add',lambda:self.edit(False)),('Edit',lambda:self.edit(True)),('Delete',self.delete)]:
                ttk.Button(toolbar,text=text,command=command).pack(side='left',padx=3)
        ttk.Button(toolbar,text='Export CSV',command=self.export).pack(side='right')
        frame=tk.Frame(self.body,bg='white'); frame.pack(fill='both',expand=True)
        cols=self.db.columns(key)
        self.tree=ttk.Treeview(frame,columns=cols,show='headings',selectmode='browse')
        for col in cols:
            self.tree.heading(col,text=col.replace('_',' ').title()); self.tree.column(col,width=125 if col!='id' else 55,minwidth=50,anchor='w',stretch=True)
        y=ttk.Scrollbar(frame,orient='vertical',command=self.tree.yview); x=ttk.Scrollbar(frame,orient='horizontal',command=self.tree.xview)
        self.tree.configure(yscrollcommand=y.set,xscrollcommand=x.set)
        y.pack(side='right',fill='y'); x.pack(side='bottom',fill='x'); self.tree.pack(fill='both',expand=True)
        self.status=tk.Label(self.body,bg='#f1f5f9',fg='#52667d',anchor='w'); self.status.pack(fill='x',pady=(10,0))
        if key in TABLES:self.tree.bind('<Double-1>',lambda e:self.edit(True) if self.tree.selection() else None)
        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        self.rows=self.db.list(self.current,self.search.get())
        for i,row in enumerate(self.rows): self.tree.insert('', 'end',iid=str(i),values=['' if v is None else v for v in row])
        self.status.config(text=f'{len(self.rows)} record(s)  •  Search matches any displayed column')

    def selected(self):
        items=self.tree.selection()
        if not items: messagebox.showinfo('Select a record','Select a row first.'); return None
        return self.rows[int(items[0])]

    def edit(self,existing):
        row=self.selected() if existing else None
        if existing and row is None:return
        table=self.current; dialog=tk.Toplevel(self); dialog.title(('Edit' if existing else 'Add')+' record'); dialog.transient(self); dialog.grab_set(); dialog.resizable(False,False)
        form=ttk.Frame(dialog,padding=22); form.pack(fill='both',expand=True)
        variables={}
        for i,(col,label,kind,optional) in enumerate(TABLES[table]):
            ttk.Label(form,text=label).grid(row=i,column=0,sticky='w',pady=7,padx=(0,12))
            value=row[i+1] if row else None; var=tk.StringVar(value='' if value is None else str(value)); variables[col]=var
            if col=='status': widget=ttk.Combobox(form,textvariable=var,values=['Present','Absent','Late','Excused'],state='readonly',width=29)
            else: widget=ttk.Entry(form,textvariable=var,width=32)
            widget.grid(row=i,column=1,sticky='ew',pady=7)
        def save():
            try:self.db.save(table,{k:v.get() for k,v in variables.items()},row[0] if row else None)
            except (sqlite3.Error,ValueError,OverflowError) as exc:messagebox.showerror('Cannot save',str(exc),parent=dialog);return
            dialog.destroy(); self.refresh()
        ttk.Button(form,text='Save record',command=save).grid(row=len(variables),column=1,sticky='e',pady=(15,0))
        dialog.bind('<Escape>',lambda e:dialog.destroy())

    def delete(self):
        row=self.selected()
        if row and messagebox.askyesno('Confirm deletion',f'Delete record ID {row[0]}? This cannot be undone.'):
            try:self.db.delete(self.current,row[0]);self.refresh()
            except sqlite3.Error as exc:messagebox.showerror('Cannot delete',str(exc))

    def export(self):
        filename=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')],initialfile=self.current+'.csv')
        if not filename:return
        try:
            with open(filename,'w',encoding='utf-8',newline='') as out:
                writer=csv.writer(out);writer.writerow(self.db.columns(self.current))
                # Guard text against spreadsheet formula injection.
                writer.writerows([["'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for v in row] for row in self.rows])
            messagebox.showinfo('Export complete',filename)
        except OSError as exc:messagebox.showerror('Export failed',str(exc))

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--db',default=str(Path(__file__).with_name('university.db')));args=parser.parse_args()
    App(Database(args.db)).mainloop()

if __name__=='__main__':main()
