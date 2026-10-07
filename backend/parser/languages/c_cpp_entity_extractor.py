from pathlib import Path

from backend.parser.languages.entity_extractor import BaseEntityExtractor


class CCppEntityExtractor(BaseEntityExtractor):
    """
    Extract common code entities from C and C++ Tree-sitter ASTs.

    Supported entities:
    - classes / structs
    - functions
    - imports
    - function calls
    """

    def extract(
        self,
        tree,
        source_code: str,
        file_path: str,
    ) -> list[dict]:

        language = self._detect_language(file_path)
        entities = []

        def get_node_text(node) -> str:
            return source_code[node.start_byte:node.end_byte]

        def get_function_name(node):
            """
            Find the function name inside a C/C++ function declarator.
            """

            declarator = node.child_by_field_name("declarator")

            if declarator is None:
                return None

            def find_name(current_node):
                if current_node.type in {
                    "identifier",
                    "field_identifier",
                    "operator_name",
                }:
                    return get_node_text(current_node)

                for child in current_node.children:
                    result = find_name(child)

                    if result:
                        return result

                return None

            return find_name(declarator)

        def visit(node, current_function=None):

            current_scope = current_function

            # ---------------------------------------------------------
            # INCLUDE
            # ---------------------------------------------------------

            if node.type == "preproc_include":

                entities.append({
                    "entity_type": "import",
                    "name": get_node_text(node),
                    "file": str(Path(file_path)),
                    "language": language,
                    "start_line": node.start_point[0] + 1,
                    "end_line": node.end_point[0] + 1,
                })

            # ---------------------------------------------------------
            # CLASS / STRUCT
            # ---------------------------------------------------------

            elif node.type in {
                "class_specifier",
                "struct_specifier",
            }:

                name_node = node.child_by_field_name("name")

                if name_node:

                    entity_type = (
                        "class"
                        if node.type == "class_specifier"
                        else "struct"
                    )

                    entities.append({
                        "entity_type": entity_type,
                        "name": get_node_text(name_node),
                        "file": str(Path(file_path)),
                        "language": language,
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    })

            # ---------------------------------------------------------
            # FUNCTION DEFINITION
            # ---------------------------------------------------------

            elif node.type == "function_definition":

                function_name = get_function_name(node)

                if function_name:

                    entities.append({
                        "entity_type": "function",
                        "name": function_name,
                        "file": str(Path(file_path)),
                        "language": language,
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    })

                    current_scope = function_name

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
                        "language": language,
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

    @staticmethod
    def _detect_language(file_path: str) -> str:

        extension = Path(file_path).suffix.lower()

        if extension in {".cpp", ".cc", ".cxx"}:
            return "cpp"

        if extension == ".c":
            return "c"

        return "c_cpp"