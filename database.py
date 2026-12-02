"""SQLite persistence. Table/column identifiers are restricted to static metadata."""
import sqlite3
import math
from pathlib import Path

# (column, human-readable label, type, nullable)
TABLES = {
    'students': [('roll_no','Roll number','text',False),('name','Full name','text',False),('email','Email','text',True),('department','Department','text',False),('semester','Semester (1–12)','int',False)],
    'faculty': [('staff_no','Staff number','text',False),('name','Full name','text',False),('email','Email','text',True),('department','Department','text',False)],
    'courses': [('code','Course code','text',False),('title','Course title','text',False),('credits','Credit hours (1–6)','int',False),('faculty_id','Faculty ID (optional)','int',True)],
    'enrollments': [('student_id','Student ID','int',False),('course_id','Course ID','int',False),('term','Term (e.g. Fall 2026)','text',False),('marks','Marks 0–100 (optional)','float',True)],
    'attendance': [('enrollment_id','Enrollment ID','int',False),('day','Date (YYYY-MM-DD)','text',False),('status','Status','text',False)],
    'fees': [('student_id','Student ID','int',False),('term','Term','text',False),('amount','Total fee (whole PKR)','int',False),('paid','Paid (whole PKR)','int',False)],
}
REPORTS = {'student_results': ['roll_no','name','code','term','marks','grade','sessions','attendance_pct'], 'fee_report': ['roll_no','name','term','amount','paid','outstanding']}

class Database:
    def __init__(self, path):
        self.conn = sqlite3.connect(path)
        self.conn.execute('PRAGMA foreign_keys=ON')
        self.conn.executescript(Path(__file__).with_name('schema.sql').read_text())

    def columns(self, table):
        return ['id'] + [f[0] for f in TABLES[table]] if table in TABLES else REPORTS[table]

    def list(self, table, query=''):
        cols = self.columns(table)
        where = ' OR '.join(f'instr(lower(CAST({c} AS TEXT)), lower(?)) > 0' for c in cols)
        return self.conn.execute(f'SELECT {", ".join(cols)} FROM {table} WHERE {where} ORDER BY {cols[0]}', [query]*len(cols)).fetchall() if query else self.conn.execute(f'SELECT {", ".join(cols)} FROM {table} ORDER BY {cols[0]}').fetchall()

    def save(self, table, raw, row_id=None):
        fields = TABLES[table]
        values = []
        for col, label, kind, optional in fields:
            val = str(raw.get(col,'')).strip()
            if not val and optional:
                values.append('' if kind == 'text' else None)
            elif not val:
                raise ValueError(f'{label} is required.')
            else:
                try:
                    parsed = int(val) if kind=='int' else float(val) if kind=='float' else val
                    if kind == 'float' and not math.isfinite(parsed):
                        raise ValueError('Non-finite number')
                    values.append(parsed)
                except ValueError:
                    raise ValueError(f'{label} must be a valid number.') from None
        cols = [f[0] for f in fields]
        with self.conn:
            if row_id is None:
                cur = self.conn.execute(f'INSERT INTO {table} ({", ".join(cols)}) VALUES ({", ".join("?" for _ in cols)})', values)
                return cur.lastrowid
            self.conn.execute(f'UPDATE {table} SET {", ".join(c+"=?" for c in cols)} WHERE id=?', values+[row_id])
            return row_id

    def delete(self, table, row_id):
        if table not in TABLES:
            raise ValueError('Invalid table')
        with self.conn:
            self.conn.execute(f'DELETE FROM {table} WHERE id=?', (row_id,))

    def summary(self):
        result = {t: self.conn.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in TABLES}
        result['outstanding'] = self.conn.execute('SELECT COALESCE(SUM(amount-paid),0) FROM fees').fetchone()[0]
        return result

    def close(self):
        self.conn.close()
