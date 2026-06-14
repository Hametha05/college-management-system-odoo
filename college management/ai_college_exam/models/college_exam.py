# -*- coding: utf-8 -*-
from odoo import fields, models


class CollegeExam(models.Model):
    _name = 'college.exam'
    _description = 'College Exam'

    name = fields.Char(string='Name', required=True)
    department_id = fields.Many2one(
        'college.department', string='Department', ondelete='set null'
    )
    exam_date = fields.Date(string='Exam Date')
    subject_ids = fields.Many2many('college.subject', string='Subjects')
