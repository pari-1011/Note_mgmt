from django.core.management.base import BaseCommand
from notes.models import Department, Semester, Subject


class Command(BaseCommand):
    help = 'Populate sample academic structure data'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample academic structure...')
        
        # Create Departments
        departments_data = [
            {'name': 'Computer Science Engineering', 'code': 'CSE', 'description': 'Department of Computer Science and Engineering'},
            {'name': 'Electronics & Communication', 'code': 'ECE', 'description': 'Department of Electronics and Communication Engineering'},
            {'name': 'Mechanical Engineering', 'code': 'ME', 'description': 'Department of Mechanical Engineering'},
            {'name': 'Civil Engineering', 'code': 'CE', 'description': 'Department of Civil Engineering'},
            {'name': 'Information Technology', 'code': 'IT', 'description': 'Department of Information Technology'},
        ]
        
        departments = {}
        for dept_data in departments_data:
            dept, created = Department.objects.get_or_create(
                code=dept_data['code'],
                defaults={
                    'name': dept_data['name'],
                    'description': dept_data['description']
                }
            )
            departments[dept_data['code']] = dept
            if created:
                self.stdout.write(f'✓ Created department: {dept.name}')
            else:
                self.stdout.write(f'- Department already exists: {dept.name}')
        
        # Create Semesters for each department
        semesters_data = [
            {'number': 1, 'name': 'First Semester'},
            {'number': 2, 'name': 'Second Semester'},
            {'number': 3, 'name': 'Third Semester'},
            {'number': 4, 'name': 'Fourth Semester'},
            {'number': 5, 'name': 'Fifth Semester'},
            {'number': 6, 'name': 'Sixth Semester'},
            {'number': 7, 'name': 'Seventh Semester'},
            {'number': 8, 'name': 'Eighth Semester'},
        ]
        
        semesters = {}
        for dept_code, dept in departments.items():
            semesters[dept_code] = {}
            for sem_data in semesters_data:
                sem, created = Semester.objects.get_or_create(
                    department=dept,
                    number=sem_data['number'],
                    defaults={'name': sem_data['name']}
                )
                semesters[dept_code][sem_data['number']] = sem
                if created:
                    self.stdout.write(f'✓ Created semester: {dept.code} - {sem.name}')
        
        # Create Subjects
        subjects_data = {
            'CSE': {
                1: [
                    {'code': 'CS101', 'name': 'Programming Fundamentals', 'credits': 4},
                    {'code': 'CS102', 'name': 'Computer Organization', 'credits': 3},
                    {'code': 'MA101', 'name': 'Engineering Mathematics I', 'credits': 4},
                    {'code': 'PH101', 'name': 'Engineering Physics', 'credits': 3},
                    {'code': 'EN101', 'name': 'Technical English', 'credits': 2},
                ],
                2: [
                    {'code': 'CS201', 'name': 'Data Structures', 'credits': 4},
                    {'code': 'CS202', 'name': 'Database Management Systems', 'credits': 4},
                    {'code': 'MA201', 'name': 'Engineering Mathematics II', 'credits': 4},
                    {'code': 'CS203', 'name': 'Digital Logic Design', 'credits': 3},
                ],
                3: [
                    {'code': 'CS301', 'name': 'Algorithms', 'credits': 4},
                    {'code': 'CS302', 'name': 'Operating Systems', 'credits': 4},
                    {'code': 'CS303', 'name': 'Computer Networks', 'credits': 4},
                    {'code': 'CS304', 'name': 'Software Engineering', 'credits': 3},
                ],
                4: [
                    {'code': 'CS401', 'name': 'Web Development', 'credits': 4},
                    {'code': 'CS402', 'name': 'Machine Learning', 'credits': 4},
                    {'code': 'CS403', 'name': 'Compiler Design', 'credits': 3},
                    {'code': 'CS404', 'name': 'Mobile App Development', 'credits': 3},
                ],
            },
            'ECE': {
                1: [
                    {'code': 'EC101', 'name': 'Circuit Analysis', 'credits': 4},
                    {'code': 'EC102', 'name': 'Electronic Devices', 'credits': 3},
                    {'code': 'MA101', 'name': 'Engineering Mathematics I', 'credits': 4},
                    {'code': 'PH101', 'name': 'Engineering Physics', 'credits': 3},
                ],
                2: [
                    {'code': 'EC201', 'name': 'Analog Electronics', 'credits': 4},
                    {'code': 'EC202', 'name': 'Digital Electronics', 'credits': 4},
                    {'code': 'EC203', 'name': 'Signals and Systems', 'credits': 4},
                ],
            },
            'ME': {
                1: [
                    {'code': 'ME101', 'name': 'Engineering Mechanics', 'credits': 4},
                    {'code': 'ME102', 'name': 'Engineering Graphics', 'credits': 3},
                    {'code': 'MA101', 'name': 'Engineering Mathematics I', 'credits': 4},
                    {'code': 'PH101', 'name': 'Engineering Physics', 'credits': 3},
                ],
                2: [
                    {'code': 'ME201', 'name': 'Thermodynamics', 'credits': 4},
                    {'code': 'ME202', 'name': 'Fluid Mechanics', 'credits': 4},
                    {'code': 'ME203', 'name': 'Material Science', 'credits': 3},
                ],
            }
        }
        
        subject_count = 0
        for dept_code, dept_subjects in subjects_data.items():
            if dept_code in departments:
                dept = departments[dept_code]
                for sem_num, subjects in dept_subjects.items():
                    if sem_num in semesters[dept_code]:
                        semester = semesters[dept_code][sem_num]
                        for subj_data in subjects:
                            subj, created = Subject.objects.get_or_create(
                                semester=semester,
                                code=subj_data['code'],
                                defaults={
                                    'name': subj_data['name'],
                                    'credits': subj_data['credits']
                                }
                            )
                            if created:
                                subject_count += 1
                                self.stdout.write(f'✓ Created subject: {subj.code} - {subj.name}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nSample data creation completed!\n'
                f'Created:\n'
                f'- {len(departments)} departments\n'
                f'- {Semester.objects.count()} semesters\n'
                f'- {Subject.objects.count()} subjects'
            )
        )
