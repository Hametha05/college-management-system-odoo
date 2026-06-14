# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import date


class CollegeDepartment(models.Model):
    _name = 'college.department'
    _description = 'College Department'
    _rec_name = 'name'

    name = fields.Char(string='Department', required=True)


class CollegeSkill(models.Model):
    _name = 'college.skill'
    _description = 'College Skill'
    _rec_name = 'name'

    name = fields.Char(string='Skill', required=True)


class CollegeStudent(models.Model):
    _name = 'college.student'
    _description = 'College Student'
    _rec_name = 'name'
    _sql_constraints = [
        ('roll_number_uniq', 'unique(roll_number)', 'Roll Number must be unique!'),
    ]

    name = fields.Char(string='Name', required=True)
    roll_number = fields.Char(string='Roll Number', required=True)
    admission_number = fields.Char(string='Admission Number')
    gender = fields.Selection(
        [('male', 'Male'), ('female', 'Female')], string='Gender'
    )
    date_of_birth = fields.Date(string='Date of Birth')
    age = fields.Integer(string='Age', compute='_compute_age', store=True)
    department_id = fields.Many2one(
        'college.department', string='Department', ondelete='set null'
    )
    section = fields.Char(string='Section')
    parent_name = fields.Char(string='Parent Name')
    parent_phone = fields.Char(string='Parent Phone')
    email = fields.Char(string='Email')
    address = fields.Text(string='Address')
    admission_date = fields.Date(string='Admission Date')
    state = fields.Selection(
        [('draft', 'Draft'), ('active', 'Active'), ('alumni', 'Alumni')],
        string='Status',
        default='draft',
    )
    image = fields.Image(string='Image')
    skills = fields.Many2many('college.skill', string='Skills')

    attendance_count = fields.Integer(
        string='Attendance', compute='_compute_counts', store=True
    )
    leave_count = fields.Integer(
        string='Leaves', compute='_compute_counts', store=True
    )
    exam_count = fields.Integer(
        string='Exams', compute='_compute_counts', store=True
    )

    @api.depends('date_of_birth')
    def _compute_age(self):
        today = date.today()
        for rec in self:
            if rec.date_of_birth:
                dob = rec.date_of_birth
                rec.age = (
                    today.year
                    - dob.year
                    - ((today.month, today.day) < (dob.month, dob.day))
                )
            else:
                rec.age = 0

    @api.depends()
    def _compute_counts(self):
        for rec in self:
            try:
                rec.attendance_count = self.env['college.attendance'].search_count(
                    [('student_id', '=', rec.id)]
                )
            except KeyError:
                rec.attendance_count = 0
            try:
                rec.leave_count = self.env['college.leave'].search_count(
                    [('student_id', '=', rec.id)]
                )
            except KeyError:
                rec.leave_count = 0
            try:
                rec.exam_count = self.env['college.marks'].search_count(
                    [('student_id', '=', rec.id)]
                )
            except KeyError:
                rec.exam_count = 0

    def action_view_attendance(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Attendance',
            'res_model': 'college.attendance',
            'view_mode': 'tree,form,graph,pivot',
            'domain': [('student_id', '=', self.id)],
            'context': {'default_student_id': self.id},
        }

    def action_view_leaves(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Leaves',
            'res_model': 'college.leave',
            'view_mode': 'tree,form,calendar',
            'domain': [('student_id', '=', self.id)],
            'context': {'default_student_id': self.id},
        }

    def action_view_exams(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Exam Marks',
            'res_model': 'college.marks',
            'view_mode': 'tree,form',
            'domain': [('student_id', '=', self.id)],
            'context': {'default_student_id': self.id},
        }

    @api.constrains('email')
    def _check_email(self):
        for rec in self:
            if rec.email and '@' not in rec.email:
                raise ValidationError('Please enter a valid email address.')


class CollegeDashboard(models.TransientModel):
    _name = 'college.dashboard'
    _description = 'College Dashboard'

    total_students = fields.Integer(string='Total Students', compute='_compute_stats')
    attendance_percentage = fields.Float(
        string='Attendance Percentage', compute='_compute_stats'
    )
    leave_count = fields.Integer(string='Leave Count', compute='_compute_stats')
    pass_percentage = fields.Float(string='Pass Percentage', compute='_compute_stats')

    def _compute_stats(self):
        student_obj = self.env['college.student']
        total_students = student_obj.search_count([])

        total_attendance = 0
        present_attendance = 0
        total_leaves = 0
        total_results = 0
        pass_results = 0

        try:
            attendance_obj = self.env['college.attendance']
            total_attendance = attendance_obj.search_count([])
            present_attendance = attendance_obj.search_count([('status', '=', 'present')])
        except KeyError:
            pass

        try:
            leave_obj = self.env['college.leave']
            total_leaves = leave_obj.search_count([])
        except KeyError:
            pass

        try:
            result_obj = self.env['college.result']
            total_results = result_obj.search_count([])
            pass_results = result_obj.search_count([('result_status', '=', 'Pass')])
        except KeyError:
            pass

        for rec in self:
            rec.total_students = total_students
            rec.leave_count = total_leaves
            rec.attendance_percentage = (
                (present_attendance / total_attendance * 100)
                if total_attendance
                else 0.0
            )
            rec.pass_percentage = (
                (pass_results / total_results * 100) if total_results else 0.0
            )
