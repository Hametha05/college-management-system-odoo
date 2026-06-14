{
    'name': 'College Student',
    'version': '1.0',
    'summary': 'Manage college student profiles',
    'description': 'Student profile management including attendance, leave and exams integration.',
    'category': 'Education',
    'author': 'Auto Generated',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'security/college_student_security.xml',
        'views/college_student_views.xml',
        'views/college_dashboard_views.xml',
        'views/college_menu.xml',
    ],
    'installable': True,
    'application': True,
}
