from http.client import UNSUPPORTED_MEDIA_TYPE
from Utils.ImportUtils.FlaskImports import Blueprint, request, jsonify
from Utils.ImportUtils.BaseDBImports import or_


class CrudRoutes:
    def __init__(self, model_class):
        self.model_class = model_class
        self.model_name = model_class.__tablename__
        self.bp = Blueprint(self.model_name, __name__, url_prefix=f"/{self.model_name}")
        self.register_routes()

    def get_blueprint(self):
        return self.bp

    def register_routes(self):
        self.bp.add_url_rule("/", view_func=self.create, methods=["POST"])
        self.bp.add_url_rule("/<id>", view_func=self.update, methods=["PUT", "POST"])
        self.bp.add_url_rule("/<id>", view_func=self.delete, methods=["DELETE"])
        self.bp.add_url_rule("/<id>", view_func=self.get, methods=["GET"])
        self.bp.add_url_rule("/", view_func=self.query, methods=["GET"])

    def create(self):
        data = request.get_json()
        try:
            instance = self.model_class()
            print(data)
            creadtedData=instance.add(data)
            return jsonify({"message": f"{self.model_name} created","data":creadtedData}), 201
        except ValueError as ve:
            return jsonify({"error": str(ve)}), 422
        except Exception as e:
            return jsonify({"error": e}), 400


    def update(self, id):
        data = request.json
        try:
            instance =self.model_class()
            if not instance:
                return jsonify({"error": "Not found"}), 404
            updatedData=instance.update(data,id)
            return jsonify({"message": f"{self.model_name} updated",data:updatedData}), 200
        except ValueError as ve:
            return jsonify({"error": str(ve)}), 422
        except Exception as e:
            return jsonify({"error": e}), 400

    def delete(self, id):
        try:
            instance =self.model_class()
            if not instance:
                return jsonify({"error": "Not found"}), 404
            instance.delete(instance,id)
            return jsonify({"message": f"{self.model_name} deleted"}), 200
        except Exception as e:
            return jsonify({"error": e}), 400

    def get(self, id):
        try:
            instance =self.model_class()
            data=instance.get(id)
            if not instance:
                return jsonify({"message": "Not found"}), 404
            return jsonify(instance.as_dict()), 200
        except Exception as e:
            return jsonify({"error": e}), 400

    def query(self):
        try:
            filters = request.args.to_dict()
            instance =self.model_class()
            results,pagination=instance.query(filters)

            return jsonify({
                "data": results,
                "total": pagination.total,
                "page": pagination.page,
                "pages": pagination.pages
            }), 200
        except Exception as e:
            return jsonify({"error": e}), 400
