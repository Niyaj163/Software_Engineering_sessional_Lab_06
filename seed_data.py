from datetime import datetime, timedelta
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.issue import Issue
from app.models.assignment import IssueAssignment
from app.models.history import IssueHistory
from app.models.notification import Notification
from app.models.feedback import Feedback
from app.patterns.user_factory import UserFactory

def seed_database(app=None):
    if app is None:
        app = create_app('development')

    with app.app_context():
        # Ensure database tables are created
        db.create_all()

        # Check if users already seeded
        if User.query.filter_by(email='admin@fixtrack.edu').first():
            print("Database already contains seed data. Skipping seeding.")
            return

        print("Seeding initial demonstration accounts and realistic campus data...")

        # 1. Create Users using UserFactory (Creational Design Pattern)
        admin = UserFactory.create_admin(
            name="Engr. Mahmudul Hasan",
            email="admin@fixtrack.edu",
            password="admin123",
            department="Campus Estate & Facility Office",
            phone="+8801711223344"
        )

        staff_elec = UserFactory.create_staff(
            name="Rafiqul Islam",
            email="staff@fixtrack.edu",
            password="staff123",
            department="Electrical Maintenance Unit",
            phone="+8801811223344"
        )

        staff_plumb = UserFactory.create_staff(
            name="Kamal Hossain",
            email="plumber@fixtrack.edu",
            password="staff123",
            department="Sanitary & Plumbing Unit",
            phone="+8801911223344"
        )

        staff_net = UserFactory.create_staff(
            name="Tanvir Ahmed",
            email="network@fixtrack.edu",
            password="staff123",
            department="Campus Network & IT Support",
            phone="+8801611223344"
        )

        student = UserFactory.create_student_teacher(
            name="Ayesha Rahman",
            email="student@fixtrack.edu",
            password="student123",
            department="Computer Science & Engineering",
            phone="+8801511223344"
        )

        teacher = UserFactory.create_student_teacher(
            name="Dr. Nazmul Karim",
            email="teacher@fixtrack.edu",
            password="teacher123",
            department="Electrical & Electronic Engineering",
            phone="+8801711998877"
        )

        db.session.add_all([admin, staff_elec, staff_plumb, staff_net, student, teacher])
        db.session.commit()

        # 2. Seed Realistic Campus Issues across statuses
        now = datetime.utcnow()

        # Issue 1: Resolved & Feedback rated
        issue1 = Issue(
            tracking_id="FIX-2026-0001",
            title="Lab 304 High-Voltage Power Socket Sparking",
            description="The main 16A outlet on workbench 4 produces visible electrical sparks when student oscilloscopes are plugged in. Hazardous condition.",
            category="Electrical",
            building="Academic Building 2",
            location_details="Room 304, Digital Electronics Lab",
            priority="Critical",
            status="Resolved",
            reporter_id=teacher.id,
            created_at=now - timedelta(days=4),
            updated_at=now - timedelta(days=1)
        )
        db.session.add(issue1)
        db.session.commit()

        assign1 = IssueAssignment(
            issue_id=issue1.id,
            staff_id=staff_elec.id,
            assigned_by_id=admin.id,
            status="Completed",
            assigned_at=now - timedelta(days=3, hours=20),
            notes="Urgent safety priority. Replace breaker and rewire outlet."
        )
        db.session.add(assign1)

        hist1_1 = IssueHistory(
            issue_id=issue1.id,
            changed_by_id=teacher.id,
            old_status=None,
            new_status="Reported",
            action_type="Issue Created",
            notes="Submitted high priority report.",
            created_at=now - timedelta(days=4)
        )
        hist1_2 = IssueHistory(
            issue_id=issue1.id,
            changed_by_id=admin.id,
            old_status="Reported",
            new_status="Assigned",
            action_type="Staff Assignment",
            notes=f"Assigned to {staff_elec.name}.",
            created_at=now - timedelta(days=3, hours=20)
        )
        hist1_3 = IssueHistory(
            issue_id=issue1.id,
            changed_by_id=staff_elec.id,
            old_status="Assigned",
            new_status="In Progress",
            action_type="Status Transition",
            notes="Inspecting circuit breaker panel on 3rd floor.",
            created_at=now - timedelta(days=2)
        )
        hist1_4 = IssueHistory(
            issue_id=issue1.id,
            changed_by_id=staff_elec.id,
            old_status="In Progress",
            new_status="Resolved",
            action_type="Status Transition",
            notes="Replaced faulty 16A Schneider wall socket and tested ground resistance (< 1.2 ohm). Safe for operation.",
            created_at=now - timedelta(days=1)
        )
        db.session.add_all([hist1_1, hist1_2, hist1_3, hist1_4])

        feedback1 = Feedback(
            issue_id=issue1.id,
            user_id=teacher.id,
            rating=5,
            comments="Prompt electrical inspection and very professional wiring replacement. Great work!",
            created_at=now - timedelta(hours=18)
        )
        db.session.add(feedback1)

        # Issue 2: In Progress
        issue2 = Issue(
            tracking_id="FIX-2026-0002",
            title="Main Washroom Water Pipe Leakage on 2nd Floor",
            description="Water is continuously dripping from the overhead ceiling joint near washroom sink 2, causing pooling on the floor.",
            category="Plumbing",
            building="Central Administrative Building",
            location_details="2nd Floor West Wing Restroom",
            priority="High",
            status="In Progress",
            reporter_id=student.id,
            created_at=now - timedelta(days=2),
            updated_at=now - timedelta(hours=5)
        )
        db.session.add(issue2)
        db.session.commit()

        assign2 = IssueAssignment(
            issue_id=issue2.id,
            staff_id=staff_plumb.id,
            assigned_by_id=admin.id,
            status="Active",
            assigned_at=now - timedelta(days=1, hours=10),
            notes="Turn off main valve if leakage worsens."
        )
        db.session.add(assign2)

        hist2_1 = IssueHistory(
            issue_id=issue2.id,
            changed_by_id=student.id,
            old_status=None,
            new_status="Reported",
            action_type="Issue Created",
            notes="Water puddle on floor.",
            created_at=now - timedelta(days=2)
        )
        hist2_2 = IssueHistory(
            issue_id=issue2.id,
            changed_by_id=admin.id,
            old_status="Reported",
            new_status="Assigned",
            action_type="Staff Assignment",
            notes=f"Assigned to {staff_plumb.name}.",
            created_at=now - timedelta(days=1, hours=10)
        )
        hist2_3 = IssueHistory(
            issue_id=issue2.id,
            changed_by_id=staff_plumb.id,
            old_status="Assigned",
            new_status="In Progress",
            action_type="Status Transition",
            notes="Procuring replacement PVC coupling and Teflon seal tape.",
            created_at=now - timedelta(hours=5)
        )
        db.session.add_all([hist2_1, hist2_2, hist2_3])

        # Issue 3: Assigned to staff
        issue3 = Issue(
            tracking_id="FIX-2026-0003",
            title="Wi-Fi Access Point Dropping Connection in CSE Lab 2",
            description="Access Point Cisco-AP-04 reboots intermittently under heavy load during practical sessions. Students cannot submit lab assignments.",
            category="Internet",
            building="CSE Academic Building",
            location_details="Room 214, Software Engineering Lab",
            priority="Medium",
            status="Assigned",
            reporter_id=student.id,
            created_at=now - timedelta(days=1),
            updated_at=now - timedelta(hours=8)
        )
        db.session.add(issue3)
        db.session.commit()

        assign3 = IssueAssignment(
            issue_id=issue3.id,
            staff_id=staff_net.id,
            assigned_by_id=admin.id,
            status="Active",
            assigned_at=now - timedelta(hours=8),
            notes="Check firmware update and PoE switch port."
        )
        db.session.add(assign3)

        hist3_1 = IssueHistory(
            issue_id=issue3.id,
            changed_by_id=student.id,
            old_status=None,
            new_status="Reported",
            action_type="Issue Created",
            notes="Network drops.",
            created_at=now - timedelta(days=1)
        )
        hist3_2 = IssueHistory(
            issue_id=issue3.id,
            changed_by_id=admin.id,
            old_status="Reported",
            new_status="Assigned",
            action_type="Staff Assignment",
            notes=f"Assigned to {staff_net.name}.",
            created_at=now - timedelta(hours=8)
        )
        db.session.add_all([hist3_1, hist3_2])

        # Issue 4: Reported (Open / Pending Assignment)
        issue4 = Issue(
            tracking_id="FIX-2026-0004",
            title="Broken Projector Ceiling Mount in Lecture Gallery 1",
            description="The Epson projector vibration damper broke, making projected lecture slides shaky and tilted. Needs tightening or replacement mount.",
            category="Classroom",
            building="Central Auditorium & Gallery Complex",
            location_details="Lecture Gallery 1, Front Tier",
            priority="Medium",
            status="Reported",
            reporter_id=teacher.id,
            created_at=now - timedelta(hours=3),
            updated_at=now - timedelta(hours=3)
        )
        db.session.add(issue4)
        db.session.commit()

        hist4_1 = IssueHistory(
            issue_id=issue4.id,
            changed_by_id=teacher.id,
            old_status=None,
            new_status="Reported",
            action_type="Issue Created",
            notes="Reported shaky ceiling mount.",
            created_at=now - timedelta(hours=3)
        )
        db.session.add(hist4_1)

        # Issue 5: Reopened issue demonstration
        issue5 = Issue(
            tracking_id="FIX-2026-0005",
            title="Air Conditioner Rattling Noise in Conference Room",
            description="Gree 2-ton Split AC unit makes a loud grinding noise after 15 minutes of operation. Unit was serviced last week but noise returned.",
            category="Electrical",
            building="Administrative Building",
            location_details="3rd Floor Syndicate Hall",
            priority="High",
            status="Reopened",
            reporter_id=teacher.id,
            created_at=now - timedelta(days=5),
            updated_at=now - timedelta(hours=2)
        )
        db.session.add(issue5)
        db.session.commit()

        assign5 = IssueAssignment(
            issue_id=issue5.id,
            staff_id=staff_elec.id,
            assigned_by_id=admin.id,
            status="Active",
            assigned_at=now - timedelta(days=4),
            notes="Check blower fan motor bearings."
        )
        db.session.add(assign5)

        hist5_1 = IssueHistory(
            issue_id=issue5.id,
            changed_by_id=teacher.id,
            old_status="Resolved",
            new_status="Reopened",
            action_type="Issue Reopened",
            notes="Noise persisted upon restarting today.",
            created_at=now - timedelta(hours=2)
        )
        db.session.add(hist5_1)

        # Notifications
        notif1 = Notification(
            user_id=student.id,
            issue_id=issue2.id,
            title="Staff Assigned: FIX-2026-0002",
            message=f"Your plumbing report '{issue2.title}' has been assigned to Kamal Hossain.",
            type="assignment",
            is_read=False,
            created_at=now - timedelta(days=1, hours=10)
        )
        notif2 = Notification(
            user_id=teacher.id,
            issue_id=issue1.id,
            title="Please Rate Resolution: FIX-2026-0001",
            message=f"Issue '{issue1.title}' was marked as Resolved. Please review and submit your feedback.",
            type="feedback",
            is_read=True,
            created_at=now - timedelta(days=1)
        )
        notif3 = Notification(
            user_id=staff_net.id,
            issue_id=issue3.id,
            title="New Task Assigned: FIX-2026-0003",
            message=f"You have been assigned to issue '{issue3.title}' by Engr. Mahmudul Hasan.",
            type="assignment",
            is_read=False,
            created_at=now - timedelta(hours=8)
        )
        db.session.add_all([notif1, notif2, notif3])

        db.session.commit()
        print("Demo database successfully seeded!")

if __name__ == '__main__':
    seed_database()
