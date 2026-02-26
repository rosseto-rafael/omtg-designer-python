from io import StringIO


class SQLWriter:

    def __init__(self, buffer=None):
        if buffer is not None and isinstance(buffer, StringIO):
            self._buffer = buffer
        else:
            self._buffer = StringIO()

    def append_comment(self, comment):
        self._buffer.write("-- " + comment + "\n")

    def append_sql(self, sql, indent_size=0):
        self._buffer.write(" " * indent_size + sql + "\n")

    def append_new_line(self):
        self._buffer.write("\n")

    def close(self):
        self._buffer.flush()

    def getvalue(self):
        return self._buffer.getvalue()

    appendComment = append_comment
    appendSQL = append_sql
    appendNewLine = append_new_line
