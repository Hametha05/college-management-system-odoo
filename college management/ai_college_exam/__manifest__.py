{
    'name': 'College Exam',
    'version': '1.0',
    'summary': 'Exam and result management for students',
    'description': 'Manage subjects, exams, marks and generate results with rank and pass/fail.',
    'category': 'Education',
    'author': 'Auto Generated',
    'depends': ['base', 'ai_college_student'],
    'data': [
        'security/ir.model.access.csv',
        'views/college_exam_menu.xml',
        'views/college_exam_views.xml',
    ],
    'installable': True,
    'application': False,
}
