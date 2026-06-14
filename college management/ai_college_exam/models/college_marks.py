# -*- coding: utf-8 -*-
from odoo import api, fields, models


class CollegeMarks(models.Model):
    _name = 'college.marks'
    _description = 'College Marks'

    student_id = fields.Many2one(
        'college.student', string='Student', required=True, ondelete='cascade'
    )
    exam_id = fields.Many2one(
        'college.exam', string='Exam', required=True, ondelete='cascade'
    )
    subject_id = fields.Many2one(
        'college.subject', string='Subject', required=True, ondelete='cascade'
    )
    max_marks = fields.Float(string='Maximum Marks')
    obtained_marks = fields.Float(string='Obtained Marks')
    grade = fields.Char(string='Grade', compute='_compute_grade', store=True)
    result = fields.Selection(
        [('pass', 'Pass'), ('fail', 'Fail')], string='Result', compute='_compute_grade', store=True
    )

    @api.depends('obtained_marks')
    def _compute_grade(self):
        for rec in self:
            if rec.obtained_marks is None:
                rec.grade = ''
                rec.result = False
                continue
            val = rec.obtained_marks
            if val >= 90:
                rec.grade = 'A+'
            elif val >= 75:
                rec.grade = 'A'
            elif val >= 60:
                rec.grade = 'B'
            elif val >= 50:
                rec.grade = 'C'
            elif val >= 40:
                rec.grade = 'D'
            else:
                rec.grade = 'E'

            rec.result = 'fail' if val < 35 else 'pass'
