# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import datetime, time


class CollegeAttendance(models.Model):
    _name = 'college.attendance'
    _description = 'College Attendance'

    student_id = fields.Many2one(
        'college.student', string='Student', required=True, ondelete='cascade'
    )
    department_id = fields.Many2one(
        'college.department',
        string='Department',
        related='student_id.department_id',
        store=True,
        readonly=True,
    )
    check_in = fields.Datetime(string='Check In')
    check_out = fields.Datetime(string='Check Out')
    late_checkin = fields.Float(
        string='Late Minutes', compute='_compute_attendance', store=True
    )
    total_hours = fields.Float(
        string='Total Hours', compute='_compute_attendance', store=True
    )
    status = fields.Selection(
        [
            ('present', 'Present'),
            ('absent', 'Absent'),
            ('leave', 'Leave'),
        ],
        string='Status',
        default='present',
    )

    @api.depends('check_in', 'check_out')
    def _compute_attendance(self):
        for rec in self:
            rec.total_hours = 0.0
            rec.late_checkin = 0.0
            if rec.check_in and rec.check_out:
                diff = rec.check_out - rec.check_in
                rec.total_hours = diff.total_seconds() / 3600.0
            if rec.check_in:
                # compute late minutes after 09:15 local time
                dt = fields.Datetime.context_timestamp(rec, rec.check_in)
                expected = dt.replace(hour=9, minute=15, second=0, microsecond=0)
                if dt > expected:
                    delta = dt - expected
                    rec.late_checkin = delta.total_seconds() / 60.0

    @api.constrains('check_in', 'check_out')
    def _check_dates(self):
        for rec in self:
            if rec.check_in and rec.check_out and rec.check_out < rec.check_in:
                raise ValidationError('Check out must be after check in.')
