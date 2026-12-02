import sys
import unittest
import sqlite3
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database import Database

class DatabaseTest(unittest.TestCase):
    def setUp(self):
        self.db = Database(':memory:')
        self.student = dict(roll_no='CS-001', name='Demo Student', email='', department='Computing', semester=3)
        self.sid = self.db.save('students', self.student)
        self.fid = self.db.save('faculty', dict(staff_no='F-001', name='Demo Faculty', email='', department='Computing'))
        self.cid = self.db.save('courses', dict(code='CS101', title='Programming', credits=3, faculty_id=self.fid))
        self.eid = self.db.save('enrollments', dict(student_id=self.sid, course_id=self.cid, term='Fall 2026', marks=88))
    def tearDown(self): self.db.close()
    def test_crud_search(self):
        self.db.save('students', dict(self.student,name='Edited Student'), self.sid)
        self.assertEqual(self.db.list('students','edited')[0][2], 'Edited Student')
        with self.assertRaises(sqlite3.IntegrityError): self.db.delete('students', self.sid)
        self.db.delete('enrollments',self.eid); self.db.delete('students',self.sid)
        self.assertEqual(self.db.list('students'), [])
    def test_reports(self):
        for day,status in [('2026-12-01','Present'),('2026-12-02','Absent'),('2026-12-03','Excused')]:
            self.db.save('attendance',dict(enrollment_id=self.eid,day=day,status=status))
        self.db.save('fees',dict(student_id=self.sid,term='Fall 2026',amount=25000,paid=10000))
        result=self.db.list('student_results')[0]
        self.assertEqual(result[5:], ('A',3,50.0))
        self.assertEqual(self.db.list('fee_report')[0][-1],15000)
        self.assertEqual(self.db.summary()['outstanding'],15000)
    def test_validation(self):
        with self.assertRaises(sqlite3.IntegrityError): self.db.save('students', self.student)
        with self.assertRaises(sqlite3.IntegrityError): self.db.save('students', dict(self.student,roll_no='CS-002',semester=13))
        with self.assertRaises(sqlite3.IntegrityError): self.db.save('fees',dict(student_id=self.sid,term='Fall',amount=100,paid=101))
        with self.assertRaises(sqlite3.IntegrityError): self.db.save('attendance',dict(enrollment_id=self.eid,day='2026-02-30',status='Present'))
        with self.assertRaises(ValueError): self.db.save('enrollments',dict(student_id=self.sid,course_id=self.cid,term='Spring',marks='NaN'))
    def test_parameterized_search(self):
        self.assertEqual(self.db.list('students', "' OR 1=1 --"), [])
if __name__ == '__main__': unittest.main()
