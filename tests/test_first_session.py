def test_first_session_skeleton():
    """占位测试：验证项目基础结构可被导入。

    真实环境下可以补充集成测试，这里主要突出“有测试思维”，避免为 Demo 写过多复杂用例。
    """
    import importlib

    assert importlib.import_module("agent.chains") is not None

