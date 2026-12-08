"""反馈问题入口：在文章顶部按钮组（article_header_end）里追加一个配置驱动的按钮，
点击后平滑滚动到页面底部的评论区（.docs-comment），让用户在已有的评论功能里
反馈问题，不再跳转到问答社区发帖页。

走 sphinx_book_theme 内置的 header_buttons 机制（和主题自带的下载/全屏/源码按钮
是同一套渲染逻辑），不需要自己写模板 HTML，图标和悬浮提示都跟随主题风格统一。
按钮的红色高亮配色 + 首次访问气泡提示样式，复用项目已有的
_static/custom-theme.css（CSS）和 _templates/layout.html（JS），不新增静态资源文件。

评论区容器 .docs-comment 定义在 _templates/content.html / contentEn.html
（由 web-docs-builder 仓库统一分发），中英文页面的 class 名一致，不需要
按语言区分滚动目标。
"""

from sphinx.application import Sphinx


def _build_report_bug_javascript() -> str:
    """生成点击按钮后执行的 JS：平滑滚动到页面底部的评论区。"""
    return (
        "(function(){"
        "var el=document.querySelector('.docs-comment');"
        "if(el){el.scrollIntoView({behavior:'smooth',block:'start'});}"
        "})()"
    )


def add_report_bug_button(app: Sphinx, pagename, templatename, context, doctree):
    """Append the report-issue button to the article header button group.

    Hooked as a low-priority html-page-context callback so it runs *after*
    sphinx_book_theme's own add_header_buttons (priority=501) has already
    populated context['header_buttons'] with the download/fullscreen buttons.
    """
    header_buttons = context.get("header_buttons")
    if header_buttons is None:
        return

    is_english = (app.config.language or "").lower().startswith("en")
    javascript = _build_report_bug_javascript()
    tooltip = (
        "Found an issue? Click to jump to the comments below"
        if is_english
        else "遇到问题？点击跳转到下方评论区反馈"
    )
    text = "Report Issue" if is_english else "反馈问题"

    header_buttons.append(
        {
            "type": "javascript",
            "javascript": javascript,
            "tooltip": tooltip,
            "icon": "fas fa-bug",
            "text": text,
            "label": "report-bug-button",
            # 红色高亮配色定义在 _static/custom-theme.css 的
            # .btn-report-bug-button 规则里（label 自动生成这个 class，
            # 不需要额外的 classes 参数）。
        }
    )


def setup(app: Sphinx):
    # priority 必须大于 sphinx_book_theme 的 add_header_buttons（501），
    # 确保 header_buttons 列表已经被主题自己的下载/全屏/源码按钮填充过，
    # 这里只是在末尾追加，不会覆盖掉已有按钮。
    app.connect("html-page-context", add_report_bug_button, priority=600)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
