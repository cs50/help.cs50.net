from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import func
import re

db = SQLAlchemy()


class Output(db.Model):
    __tablename__ = "outputs"
    mysql_default_charset = "utf8",
    mysql_collate = "utf8_general_ci"
    id = db.Column(db.BigInteger, primary_key=True, nullable=False, autoincrement=True)
    output = db.Column(db.Text)

class Input(db.Model):
    __tablename__ = "inputs"
    mysql_default_charset = "utf8",
    mysql_collate =  "utf8_general_ci"
    id = db.Column(db.BigInteger, primary_key=True, nullable=False, autoincrement=True)
    cmd = db.Column(db.String(length=1024), nullable=True)
    _script = db.Column("script", db.Text, nullable=False)
    username = db.Column(db.String(length=32), nullable=True, index=True)
    created = db.Column(db.DateTime, default=func.now(), index=True)
    output_id = db.Column(db.BigInteger, db.ForeignKey("outputs.id"), nullable=True)
    reviewed = db.Column(db.Boolean, default=False, index=True)

    # getter, strips ANSI codes
    @property
    def script(self):
        return re.compile(r"\x1b[^m]*m").sub("", self._script)

    # setter, preserves ANSI codes
    @script.setter
    def script(self, script):
        self._script = script

# logs input (and any helpful output)
def log(cmd, username, script, output):
    output_id = None
    if (output):
        help_out = Output(output=output)
        db.session.add(help_out)
        db.session.flush()
        output_id = help_out.id
    help_in = Input(cmd=cmd, username=username, script=script, output_id=output_id, created=datetime.now(timezone.utc).replace(tzinfo=None))
    db.session.add(help_in)
    try:
        db.session.commit()
    except:
        db.session.rollback()
        raise

# gets unreviewed inputs with no output
def unreviewed_matchless():
    return Input.query.filter(Input.output_id==None, Input.reviewed==False).order_by(Input.created)

# mark an input as reviewed
def mark_reviewed(input_id):
    row = db.session.get(Input, input_id)
    if (row != None):
        row.reviewed = True
    try:
        db.session.commit()
    except:
        db.session.rollback()
        raise
