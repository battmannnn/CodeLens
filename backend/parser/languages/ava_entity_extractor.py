from pathlib import Path

from backend.parser.languages.entity_extractor import (
    BaseEntityExtractor,
)


class JavaEntityExtractor(BaseEntityExtractor):
    """
    Extract classes, methods, and imports from a Java Tree-sitter AST.
    """

    def extract(
        self,
        tree,
        source_code: str,
        file_path: str,
    ) -> list[dict]:

        lines = source_code.splitlines()
        entities = []

        def get_node_text(node) -> str:
            return source_code[
                node.start_byte:node.end_byte
            ]

        def visit(node):
            node_type = node.type

            # Java class
            if node_type == "class_declaration":

                name_node = node.child_by_field_name("name")

                if name_node:
                    entities.append(
                        {
                            "entity_type": "class",
                            "name": get_node_text(name_node),
                            "file": str(Path(file_path)),
                            "language": "java",
                            "start_line": node.start_point[0] + 1,
                            "end_line": node.end_point[0] + 1,
                        }
                    )

            # Java method
            elif node_type == "method_declaration":

                name_node = node.child_by_field_name("name")

                if name_node:
                    entities.append(
                        {
                            "entity_type": "method",
                            "name": get_node_text(name_node),
                            "file": str(Path(file_path)),
                            "language": "java",
                            "start_line": node.start_point[0] + 1,
                            "end_line": node.end_point[0] + 1,
                        }
                    )

            # Java import
            elif node_type == "import_declaration":

                entities.append(
                    {
                        "entity_type": "import",
                        "name": get_node_text(node),
                        "file": str(Path(file_path)),
                        "language": "java",
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    }
                )

            for child in node.children:
                visit(child)

        visit(tree.root_node)

        return entities