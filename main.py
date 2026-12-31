# SkyBOT 自有插件：刷抖音（纯标准库）
# 用法：抖音热榜 / 抖音解析 <分享链接>
import json
import re
import urllib.request

from skybot import Star, command

UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148"


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=8) as r:
        return r.geturl(), r.read().decode("utf-8", "ignore")


class Main(Star):
    @command("抖音热榜")
    def hot(self, event):
        try:
            _, text = _get("https://www.douyin.com/aweme/v1/web/hot/search/list/"
                           "?device_platform=webapp&aid=6383&channel=channel_pc_web")
            data = json.loads(text)
            words = data.get("data", {}).get("word_list", [])
        except Exception as e:
            return f"抖音热榜拉取失败：{e}（抖音接口可能改版或要验证）"
        if not words:
            return "抖音热榜没拉到数据（接口可能要验证，稍后再试）。"
        lines = ["抖音热榜："]
        for i, w in enumerate(words[:10], 1):
            lines.append(f"{i}. {w.get('word', '')}（热度 {w.get('hot_value', '')}）")
        return "\n".join(lines)

    @command("抖音解析")
    def parse(self, event):
        m = re.search(r"https?://\S+", event.text)
        if not m:
            return "用法：抖音解析 分享链接"
        url = m.group(0)
        try:
            final, html = _get(url)
            vid = ""
            vm = re.search(r"/video/(\d+)", final) or re.search(r"video_id=(\d+)", final)
            if vm:
                vid = vm.group(1)
            if vid:
                _, html = _get(f"https://www.iesdouyin.com/share/video/{vid}/")
            title = ""
            tm = re.search(r'"desc"\s*:\s*"([^"]+)"', html)
            if tm:
                title = tm.group(1).encode().decode("unicode_escape", "ignore")
            author = ""
            am = re.search(r'"nickname"\s*:\s*"([^"]+)"', html)
            if am:
                author = am.group(1).encode().decode("unicode_escape", "ignore")
        except Exception as e:
            return f"抖音解析失败：{e}（链接可能过期或要验证）"
        if not title and not vid:
            return "没解析出视频信息（链接可能过期或抖音改版）。"
        lines = ["抖音视频："]
        if title:
            lines.append(f"标题：{title[:100]}")
        if author:
            lines.append(f"作者：{author}")
        if vid:
            lines.append(f"视频ID：{vid}")
            lines.append(f"链接：https://www.douyin.com/video/{vid}")
        return "\n".join(lines)
