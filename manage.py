from flask.cli import FlaskGroup, run_command

from app import app

if __name__ == "__main__":
    cli = FlaskGroup(create_app=lambda: app)
    cli.add_command(run_command, "runserver")
    cli()
