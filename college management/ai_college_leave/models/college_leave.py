# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError, AccessError
from datetime import date, timedelta, datetime, time


class CollegeLeave(models.Model):
    _name = 'college.leave'
    _description = 'College Leave'

    student_id = fields.Many2one(
        'college.student', string='Student', required=True, ondelete='cascade'
    )
    leave_type = fields.Selection(
        [
            ('sick', 'Sick'),
            ('casual', 'Casual'),
            ('emergency', 'Emergency'),
        ],
        string='Leave Type',
        required=True,
    )
    date_from = fields.Date(string='From', required=True)
    date_to = fields.Date(string='To', required=True)
    reason = fields.Text(string='Reason')
    days = fields.Float(string='Days', compute='_compute_days', store=True)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('submitted', 'Submitted'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        string='Status',
        default='draft',
    )
    approved_by = fields.Many2one('res.users', string='Approved By', readonly=True)

    @api.depends('date_from', 'date_to')
    def _compute_days(self):
        for rec in self:
            if rec.date_from and rec.date_to:
                rec.days = (rec.date_to - rec.date_from).days + 1
            else:
                rec.days = 0.0

    @api.constrains('date_from', 'date_to', 'student_id')
    def _check_leave_constraints(self):
        today = date.today()
        for rec in self:
            if rec.date_from and rec.date_to:
                if rec.date_from < today:
                    raise ValidationError('Leave cannot start in the past.')
                if rec.date_to < rec.date_from:
                    raise ValidationError('End date must be after start date.')
                if rec.days > 2:
                    raise ValidationError('Leave duration cannot exceed 2 days.')
                overlap = self.search([
                    ('id', '!=', rec.id),
                    ('student_id', '=', rec.student_id.id),
                    ('state', 'in', ['draft', 'submitted', 'approved']),
                    ('date_from', '<=', rec.date_to),
                    ('date_to', '>=', rec.date_from),
                ])
                if overlap:
                    raise ValidationError(
                        'You already have a leave request overlapping this period.'
                    )

    def action_submit(self):
        for rec in self:
            # Allow any user to submit a leave request (full access)
            rec.state = 'submitted'

    def action_approve(self):
        for rec in self:
            if not (
                self.env.user.has_group('ai_college_leave.group_college_teacher')
                or self.env.user.has_group('base.group_system')
            ):
                raise AccessError('Only teachers or administrators can approve leaves.')
            rec.state = 'approved'
            rec.approved_by = self.env.user
            rec._create_attendance_records()

    def action_reject(self):
        for rec in self:
            if not (
                self.env.user.has_group('ai_college_leave.group_college_teacher')
                or self.env.user.has_group('base.group_system')
            ):
                raise AccessError('Only teachers or administrators can reject leaves.')
            rec.state = 'rejected'

    def _create_attendance_records(self):
        attendance = self.env['college.attendance']
        for rec in self:
            if rec.state != 'approved':
                continue
            start_date = rec.date_from
            end_date = rec.date_to
            day = start_date
            while day <= end_date:
                # mark leave attendance for each day
                check_in_dt = datetime.combine(day, time(hour=9, minute=0))
                attendance.create(
                    {
                        'student_id': rec.student_id.id,
                        'check_in': fields.Datetime.to_string(check_in_dt),
                        'status': 'leave',
                    }
                )
                day += timedelta(days=1)
