from flask import Flask, jsonify, request
from models import Event, Task, db

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasks.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
with app.app_context():
    db.create_all()


@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "Missing title"}), 400

    new_task = Task(
        title=data["title"],
        description=data.get("description"),
        status=data.get("status", "pending"),
    )
    db.session.add(new_task)
    db.session.commit()

    event = Event(task_id=new_task.id, event_type="created")
    db.session.add(event)
    db.session.commit()

    return jsonify(
        {
            "id": new_task.id,
            "title": new_task.title,
            "description": new_task.description,
            "status": new_task.status,
            "created_at": new_task.created_at.isoformat(),
        }
    ), 201


@app.route("/tasks", methods=["GET"])
def get_tasks():
    tasks = Task.query.all()
    result = []
    for t in tasks:
        result.append(
            {
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "status": t.status,
                "created_at": t.created_at.isoformat(),
            }
        )

    return jsonify(result)


@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify(
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "created_at": task.created_at.isoformat(),
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
