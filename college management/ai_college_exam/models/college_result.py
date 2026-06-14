# -*- coding: utf-8 -*-
from odoo import api, fields, models


class CollegeResult(models.Model):
    _name = 'college.result'
    _description = 'College Result'

    student_id = fields.Many2one(
        'college.student', string='Student', required=True, ondelete='cascade'
    )
    exam_id = fields.Many2one(
        'college.exam', string='Exam', required=True, ondelete='cascade'
    )
    total_marks = fields.Float(string='Total Marks', compute='_compute_results', store=True)
    percentage = fields.Float(string='Percentage', compute='_compute_results', store=True)
    rank = fields.Integer(string='Rank', compute='_compute_results', store=True)
    result_status = fields.Char(string='Result Status', compute='_compute_results', store=True)

    @api.depends('student_id', 'exam_id')
    def _compute_results(self):
        for rec in self:
            marks = self.env['college.marks'].search([
                ('student_id', '=', rec.student_id.id),
                ('exam_id', '=', rec.exam_id.id),
            ])
            total = sum(m.max_marks or 0.0 for m in marks)
            obtained = sum(m.obtained_marks or 0.0 for m in marks)
            rec.total_marks = obtained
            rec.percentage = (obtained / total * 100) if total else 0.0
            rec.result_status = 'Pass'
            if any(m.result == 'fail' for m in marks):
                rec.result_status = 'Fail'

            # compute rank per exam and department
            if rec.exam_id and rec.student_id.department_id:
                results = self.search([
                    ('exam_id', '=', rec.exam_id.id),
                    ('student_id.department_id', '=', rec.student_id.department_id.id),
                ])
                # determine rank based on percentage (higher is better)
                percentages = sorted(
                    [r.percentage or 0.0 for r in results], reverse=True
                )
                if percentages:
                    current_pct = rec.percentage or 0.0
                    if current_pct in percentages:
                        rec.rank = 1 + percentages.index(current_pct)
                    else:
                        rec.rank = 0
                else:
                    rec.rank = 0
