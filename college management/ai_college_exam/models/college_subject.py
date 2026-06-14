# -*- coding: utf-8 -*-
from odoo import fields, models


class CollegeSubject(models.Model):
    _name = 'college.subject'
    _description = 'College Subject'

    name = fields.Char(string='Name', required=True)
    code = fields.Char(string='Code')
