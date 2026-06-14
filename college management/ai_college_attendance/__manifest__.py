{
    'name': 'College Attendance',
    'version': '1.0',
    'summary': 'Manage student attendance',
    'description': 'Attendance tracking with late check-in calculation and reporting.',
    'category': 'Education',
    'author': 'Auto Generated',
    'depends': ['base', 'ai_college_student'],
    'data': [
        'security/ir.model.access.csv',
        'views/college_attendance_views.xml',
        'views/college_attendance_menu.xml',
    ],
    'installable': True,
    'application': False,
}
