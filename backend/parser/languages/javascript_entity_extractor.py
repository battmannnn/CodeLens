from pathlib import Path

from backend.parser.languages.entity_extractor import BaseEntityExtractor


class JavaScriptEntityExtractor(BaseEntityExtractor):
    def extract(
        self,
        tree,
        source_code: str,
        file_path: str,
    ) -> list[dict]:

        entities = []

        def get_node_text(node) -> str:
            return source_code[node.start_byte:node.end_byte]

        def visit(node, current_function=None):
            current_scope = current_function

            # ---------------------------------------------------------
            # IMPORT
            # ---------------------------------------------------------
            if node.type == "import_statement":
                entities.append({
                    "entity_type": "import",
                    "name": get_node_text(node),
                    "file": str(Path(file_path)),
                    "language": "javascript",
                    "start_line": node.start_point[0] + 1,
                    "end_line": node.end_point[0] + 1,
                })

            # ---------------------------------------------------------
            # CLASS
            # ---------------------------------------------------------
            elif node.type == "class_declaration":
                name_node = node.child_by_field_name("name")

                if name_node:
                    class_name = get_node_text(name_node)

                    entities.append({
                        "entity_type": "class",
                        "name": class_name,
                        "file": str(Path(file_path)),
                        "language": "javascript",
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    })

            # ---------------------------------------------------------
            # FUNCTION
            # ---------------------------------------------------------
            elif node.type == "function_declaration":
                name_node = node.child_by_field_name("name")

                if name_node:
                    function_name = get_node_text(name_node)

                    entities.append({
                        "entity_type": "function",
                        "name": function_name,
                        "file": str(Path(file_path)),
                        "language": "javascript",
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    })

                    current_scope = function_name

            # ---------------------------------------------------------
            # METHOD
            # ---------------------------------------------------------
            elif node.type == "method_definition":
                name_node = node.child_by_field_name("name")

                if name_node:
                    method_name = get_node_text(name_node)

                    entities.append({
                        "entity_type": "method",
                        "name": method_name,
                        "file": str(Path(file_path)),
                        "language": "javascript",
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    })

                    current_scope = method_name

            # ---------------------------------------------------------
            # FUNCTION CALL
            # ---------------------------------------------------------
            elif node.type == "call_expression":
                function_node = node.child_by_field_name("function")

                if function_node:
                    called_name = get_node_text(function_node)

                    entities.append({
                        "entity_type": "call",
                        "name": called_name,
                        "file": str(Path(file_path)),
                        "language": "javascript",
                        "caller": current_scope,
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    })

            # ---------------------------------------------------------
            # VISIT CHILDREN
            # ---------------------------------------------------------
            for child in node.children:
                visit(
                    child,
                    current_function=current_scope,
                )

        visit(tree.root_node)

        return entities