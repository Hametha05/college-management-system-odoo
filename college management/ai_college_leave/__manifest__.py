{
    'name': 'College Leave',
    'version': '1.0',
    'summary': 'Student leave management with approval workflow',
    'description': 'Leave requests with submit/approve/reject workflow and automatic attendance marking.',
    'category': 'Education',
    'author': 'Auto Generated',
    'depends': ['base', 'ai_college_student', 'ai_college_attendance'],
    'data': [
        'security/college_leave_security.xml',
        'security/ir.model.access.csv',
        'views/college_leave_views.xml',
        'views/college_leave_menu.xml',
    ],
    'installable': True,
    'application': False,
}
