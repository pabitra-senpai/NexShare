from commands import build_bot_commands, collect_commands, extract_commands_from_filter


class FakeFilter:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


def test_extract_commands_from_nested_filter():
    tree = FakeFilter(
        base=FakeFilter(commands={"start"}),
        other=FakeFilter(
            base=FakeFilter(commands={"genlink", "batch"}),
            other=FakeFilter(commands={"restart"}),
        ),
    )
    assert extract_commands_from_filter(tree) == {"start", "genlink", "batch", "restart"}


def test_extract_commands_from_list():
    assert extract_commands_from_filter([FakeFilter(commands={"id"}), None]) == {"id"}


def test_collect_commands_from_client():
    class Handler:
        def __init__(self, commands):
            self.filters = FakeFilter(commands=commands)

    class Dispatcher:
        groups = {0: [Handler({"start"})], 1: [Handler({"files", "file"})]}

    class Client:
        dispatcher = Dispatcher()

    assert collect_commands(Client()) == ["file", "files", "start"]


def test_build_bot_commands():
    commands = build_bot_commands(["start", "unknown_cmd"])
    assert commands[0].command == "start"
    assert "Start" in commands[0].description
    assert commands[1].description == "Command"
