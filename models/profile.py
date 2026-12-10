from extensions import db


class Profile(db.Model):

    __tablename__ = "profiles"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    full_name = db.Column(db.String(150))

    phone = db.Column(db.String(15))

    address = db.Column(db.Text)

    profile_image = db.Column(db.String(255))

    user = db.relationship(
        "User",
        backref=db.backref("profile", uselist=False)
    )