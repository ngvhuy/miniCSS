class CompileError(Exception):
    """An error in the user's program. Reported as file:line:col: error[CODE]: msg."""

    def __init__(self, code, message, line=1, column=1):
        super().__init__(message)
        self.code = code
        self.message = message
        self.line = line
        self.column = column

    def format(self, filename):
        return f"{filename}:{self.line}:{self.column}: error[{self.code}]: {self.message}"
