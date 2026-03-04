from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Block(db.Model):
    __tablename__ = 'block'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)

    rooms = db.relationship('Room', backref='block', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name
        }


class Room(db.Model):
    __tablename__ = 'room'

    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(50), nullable=False)
    block_id = db.Column(db.Integer, db.ForeignKey('block.id'), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    occupied_count = db.Column(db.Integer, default=0)

    students = db.relationship('Student', backref='room', lazy=True)

    @property
    def is_available(self):
        return self.occupied_count < self.capacity

    @property
    def vacancy(self):
        return self.capacity - self.occupied_count

    def to_dict(self):
        return {
            'id': self.id,
            'room_number': self.room_number,
            'block_id': self.block_id,
            'block_name': self.block.name if self.block else None,
            'capacity': self.capacity,
            'occupied_count': self.occupied_count,
            'vacancy': self.vacancy,
            'is_available': self.is_available
        }


class Student(db.Model):
    __tablename__ = 'student'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    register_number = db.Column(db.String(50), nullable=False, unique=True)
    year = db.Column(db.Integer, nullable=False)  # 1 to 4
    department = db.Column(db.String(100), nullable=False)
    preference_block = db.Column(db.String(100), nullable=True)
    allocated_room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'register_number': self.register_number,
            'year': self.year,
            'department': self.department,
            'preference_block': self.preference_block,
            'allocated_room_id': self.allocated_room_id,
            'allocated_room': self.room.room_number if self.room else None,
            'allocated_block': self.room.block.name if self.room and self.room.block else None
        }