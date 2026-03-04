from flask import Flask, request, jsonify, send_from_directory
from models import db, Student, Block, Room

app = Flask(__name__, static_folder="static")

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hostel.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()
    print("[INFO] Database ready")


# ─────────────────────────────────────────────
# Serve Frontend
# ─────────────────────────────────────────────
@app.route('/')
def home():
    return send_from_directory(app.static_folder, "index.html")


# ─────────────────────────────────────────────
# BLOCK ROUTES
# ─────────────────────────────────────────────
@app.route('/blocks', methods=['GET'])
def get_blocks():
    blocks = Block.query.all()
    return jsonify([b.to_dict() for b in blocks])


@app.route('/blocks', methods=['POST'])
def add_block():
    data = request.get_json()

    if not data or not data.get('name'):
        return jsonify({'error': 'Block name required'}), 400

    if Block.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Block already exists'}), 409

    block = Block(name=data['name'])
    db.session.add(block)
    db.session.commit()

    return jsonify({'message': 'Block added'}), 201


# ─────────────────────────────────────────────
# ROOM ROUTES
# ─────────────────────────────────────────────
@app.route('/rooms', methods=['GET'])
def get_rooms():
    rooms = Room.query.all()
    return jsonify([r.to_dict() for r in rooms])


@app.route('/rooms', methods=['POST'])
def add_room():
    data = request.get_json()

    required = ['room_number', 'block_id', 'capacity']
    for field in required:
        if field not in data:
            return jsonify({'error': f'{field} required'}), 400

    room = Room(
        room_number=data['room_number'],
        block_id=data['block_id'],
        capacity=int(data['capacity']),
        occupied_count=0
    )

    db.session.add(room)
    db.session.commit()

    return jsonify({'message': 'Room added'}), 201


# ─────────────────────────────────────────────
# STUDENT ROUTES
# ─────────────────────────────────────────────
@app.route('/students', methods=['GET'])
def get_students():
    students = Student.query.all()
    return jsonify([s.to_dict() for s in students])


@app.route('/students', methods=['POST'])
def add_student():
    data = request.get_json()

    required = ['name', 'register_number', 'year', 'department']
    for field in required:
        if field not in data:
            return jsonify({'error': f'{field} required'}), 400

    if Student.query.filter_by(register_number=data['register_number']).first():
        return jsonify({'error': 'Duplicate application detected'}), 409

    student = Student(
        name=data['name'],
        register_number=data['register_number'],
        year=int(data['year']),
        department=data['department'],
        preference_block=data.get('preference_block'),
        allocated_room_id=None
    )

    db.session.add(student)
    db.session.commit()

    return jsonify({'message': 'Student added'}), 201


# ─────────────────────────────────────────────
# ALLOCATION
# ─────────────────────────────────────────────
@app.route('/allocate', methods=['POST'])
def allocate():

    # Reset
    Room.query.update({Room.occupied_count: 0})
    for s in Student.query.all():
        s.allocated_room_id = None
    db.session.commit()

    students = Student.query.order_by(
        Student.year.desc(),
        Student.id.asc()
    ).all()

    allocated = 0

    for student in students:
        rooms = Room.query.all()

        for room in rooms:
            if room.occupied_count < room.capacity:
                student.allocated_room_id = room.id
                room.occupied_count += 1
                allocated += 1
                break

    db.session.commit()

    return jsonify({'message': 'Allocation complete', 'allocated': allocated})


# ─────────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────────
@app.route('/allocation-summary')
def summary():
    total_students = Student.query.count()
    allocated = Student.query.filter(Student.allocated_room_id != None).count()

    total_capacity = db.session.query(db.func.sum(Room.capacity)).scalar() or 0
    total_occupied = db.session.query(db.func.sum(Room.occupied_count)).scalar() or 0

    return jsonify({
        'total_students': total_students,
        'allocated': allocated,
        'unallocated': total_students - allocated,
        'total_capacity': total_capacity,
        'vacancy': total_capacity - total_occupied
    })

# ──────────────────────────────────────────────────────────────
# LEVEL 3 FEATURES
# ──────────────────────────────────────────────────────────────


# ─── WAITLIST PRIORITY ENGINE ─────────────────────────────────
@app.route('/waitlist', methods=['GET'])
def get_waitlist():
    """
    Students without rooms automatically enter the waitlist.
    Priority:
    4th year > 3rd year > 2nd year > 1st year
    """

    waitlisted_students = Student.query.filter(
        Student.allocated_room_id == None
    ).order_by(
        Student.year.desc(),
        Student.id.asc()
    ).all()

    return jsonify([s.to_dict() for s in waitlisted_students]), 200



# ─── ROOM SWAPPING MODULE ─────────────────────────────────────
@app.route('/swap-room', methods=['POST'])
def swap_room():
    """
    Allows admin to swap rooms between two students.
    """

    data = request.get_json()

    if not data or "student1" not in data or "student2" not in data:
        return jsonify({"error": "student1 and student2 required"}), 400

    student1 = Student.query.get(data["student1"])
    student2 = Student.query.get(data["student2"])

    if not student1 or not student2:
        return jsonify({"error": "Student not found"}), 404

    # Swap room IDs
    temp_room = student1.allocated_room_id
    student1.allocated_room_id = student2.allocated_room_id
    student2.allocated_room_id = temp_room

    db.session.commit()

    print(f"[ADMIN] Room swap executed between {student1.name} and {student2.name}")

    return jsonify({
        "message": "Rooms swapped successfully",
        "student1": student1.to_dict(),
        "student2": student2.to_dict()
    }), 200



# ─── ANALYTICS DASHBOARD ──────────────────────────────────────
@app.route('/analytics', methods=['GET'])
def analytics():
    """
    Provides analytics for admin dashboard:
    - Occupancy percentage
    - Department distribution
    """

    total_capacity = db.session.query(db.func.sum(Room.capacity)).scalar() or 0
    total_occupied = db.session.query(db.func.sum(Room.occupied_count)).scalar() or 0

    occupancy_rate = 0
    if total_capacity > 0:
        occupancy_rate = round((total_occupied / total_capacity) * 100, 2)

    dept_distribution = db.session.query(
        Student.department,
        db.func.count(Student.id)
    ).group_by(Student.department).all()

    dept_distribution_dict = {dept: count for dept, count in dept_distribution}

    return jsonify({
        "occupancy_rate": occupancy_rate,
        "department_distribution": dept_distribution_dict
    }), 200
# ─────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)
    # ──────────────────────────────────────────────────────────────
