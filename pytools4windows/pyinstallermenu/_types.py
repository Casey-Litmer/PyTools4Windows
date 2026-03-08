from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DataBase:
    pass

@dataclass
class SaveData(DataBase):
    outpath: str
    cwd: str
    history_length: int
    command_history: list["CommandData"]

@dataclass
class CommandData(DataBase):
    py_file_path: Optional[str] = None
    exe_name: Optional[str] = None
    outpath: Optional[str] = None
    dependencies: list[str] = field(default_factory=list)