from ai.emotion import analyze_local


def test_local_emotion_analysis():
    assert analyze_local("今天实验终于成功了，太棒了！").mood == "excited"
    assert analyze_local("我好累，想睡觉").mood == "sleepy"
    assert analyze_local("随便聊聊天").mood == "calm"

