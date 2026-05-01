from __future__ import annotations

import webbrowser

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.screen import Screen
from textual.widgets import Footer, Header, Label, ListItem, ListView, Markdown, Static

from hn_digest.store import PostEntry, PostStore, Status

_STATUS_ICON = {
    Status.LOADING: "[yellow]⟳[/yellow]",
    Status.DONE: "[green]✓[/green]",
    Status.CACHED: "[cyan]✓[/cyan]",
}


def _entry_label(entry: PostEntry) -> str:
    icon = _STATUS_ICON[entry.status]
    title = entry.post.title
    if entry.digest and entry.digest.translated_title:
        title = f"{title}  [{entry.digest.translated_title}]"
    return f"{icon} {title}"


class DetailScreen(Screen):
    BINDINGS = [
        Binding("escape", "app.pop_screen", "Back", show=False),
        Binding("q", "app.pop_screen", "Back", show=False),
        Binding("left", "app.pop_screen", "Back"),
        Binding("o", "open_url", "Open in browser"),
    ]

    def __init__(self, entry: PostEntry, store: PostStore) -> None:
        super().__init__()
        self._entry = entry
        self._store = store

    def compose(self) -> ComposeResult:
        yield Header()
        yield Markdown(self._build_md(), id="detail-content")
        yield Footer()

    def on_mount(self) -> None:
        self._store.subscribe(self._on_store_update)

    def _on_store_update(self, index: int) -> None:
        updated = self._store.entries[index]
        if updated is self._entry:
            self.query_one("#detail-content", Markdown).update(self._build_md())

    def _build_md(self) -> str:
        e = self._entry
        lines = [f"# {e.post.title}"]
        if e.digest and e.digest.translated_title:
            lines.append(f"_{e.digest.translated_title}_")
        meta = f"Score: {e.post.score}  |  {e.post.url}"
        if e.digest and e.digest.cached_at:
            meta += f"  |  cached {e.digest.cached_at}"
        lines += [meta, ""]
        if e.digest:
            lines += [
                "## Summary", e.digest.summary, "",
                "## Skeptical View", e.digest.skeptical_view, "",
                "## Community Discussion", e.digest.community_discussion,
            ]
        else:
            lines.append("_Digest not yet available._")
        return "\n".join(lines)

    def action_open_url(self) -> None:
        webbrowser.open(self._entry.post.url)


class ListScreen(Screen):
    BINDINGS = [
        Binding("q", "app.quit", "Quit", priority=True),
        Binding("j", "move_down", "Down", show=False),
        Binding("down", "move_down", "Down", key_display="j/↓", priority=True),
        Binding("k", "move_up", "Up", show=False),
        Binding("up", "move_up", "Up", key_display="k/↑", priority=True),
        Binding("enter", "open_detail", "Open", show=False),
        Binding("right", "open_detail", "Open", key_display="→/Enter", priority=True),
    ]

    def __init__(self, store: PostStore) -> None:
        super().__init__()
        self._store = store

    def compose(self) -> ComposeResult:
        yield Header()
        yield ListView(
            *[ListItem(Label(_entry_label(e)), id=f"post-{e.post.id}") for e in self._store.entries],
            id="post-list",
        )
        yield Footer()

    def on_mount(self) -> None:
        self._store.subscribe(self._on_store_update)

    def _on_store_update(self, index: int) -> None:
        entry = self._store.entries[index]
        item = self.query_one(f"#post-{entry.post.id}", ListItem)
        item.query_one(Label).update(_entry_label(entry))

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        self.action_open_detail()

    def action_open_detail(self) -> None:
        index = self.query_one("#post-list", ListView).index
        if index is not None:
            entry = self._store.entries[index]
            self.app.push_screen(DetailScreen(entry, self._store))

    def action_move_down(self) -> None:
        self.query_one("#post-list", ListView).action_cursor_down()

    def action_move_up(self) -> None:
        self.query_one("#post-list", ListView).action_cursor_up()


class HNDigestApp(App):
    CSS = """
    ListView {
        height: 1fr;
    }
    Markdown {
        height: 1fr;
        overflow-y: scroll;
    }
    """

    def __init__(self, store: PostStore) -> None:
        super().__init__()
        self._store = store

    def on_mount(self) -> None:
        self.push_screen(ListScreen(self._store))
