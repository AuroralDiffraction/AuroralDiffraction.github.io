/* Hugo site helpers for the Obsidian vault in content/.
 *
 * Commands (Ctrl/Cmd+P, type "Hugo"):
 *   New blog post / interactive post / project   folder + index.md from _templates/, opened ready to write
 *   Add Chinese (or English) translation          copies the note to index.zh.md (or back), sets `original`
 *   Insert 3D model / HTML embed / callout        shortcode snippets, picking files from the note's folder
 *   Start / stop preview, open this note on the preview site   runs `hugo server -D` in the repo (desktop only)
 *
 * Plain JavaScript, no build step. Settings live in data.json next to this file (not committed).
 */
const { Plugin, Modal, Setting, Notice, PluginSettingTab, FuzzySuggestModal, TFile, TFolder, Platform, normalizePath } = require("obsidian");

const SECTIONS = {
  blog: { label: "Blog post", template: "Blog post", folder: "blog" },
  interactive: { label: "Interactive post", template: "Interactive post", folder: "interactive" },
  projects: { label: "Project", template: "Project", folder: "projects" },
};

const DEFAULTS = { hugoPath: "hugo", templatesFolder: "_templates", openBrowser: true };

function slugify(text) {
  return text
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/&/g, " and ")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 80);
}
const today = () => {
  const d = new Date(), p = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
};
const yamlString = (s) => s.replace(/\\/g, "\\\\").replace(/"/g, '\\"');

// A Markdown file's language and the name of the same page in the other language.
//   index.md <-> index.zh.md, my-post.md <-> my-post.zh.md
function translationName(name) {
  const m = name.match(/^(.*?)(\.zh)?\.md$/);
  if (!m) return null;
  return m[2] ? { from: "zh", to: "en", name: `${m[1]}.md` } : { from: "en", to: "zh", name: `${m[1]}.zh.md` };
}

class NewPageModal extends Modal {
  constructor(app, plugin, kind) {
    super(app);
    this.plugin = plugin;
    this.kind = kind;
    this.title = "";
    this.slug = "";
    this.slugEdited = false;
    this.lang = "en";
  }
  onOpen() {
    const { contentEl } = this;
    const sec = SECTIONS[this.kind];
    this.titleEl.setText(`New ${sec.label.toLowerCase()}`);
    let slugInput;
    new Setting(contentEl).setName("Title").addText((t) => {
      t.setPlaceholder("Designing a bandgap reference").onChange((v) => {
        this.title = v;
        if (!this.slugEdited) { this.slug = slugify(v); slugInput.setValue(this.slug); }
      });
      window.setTimeout(() => t.inputEl.focus(), 0);
      t.inputEl.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); this.submit(); } });
    });
    new Setting(contentEl)
      .setName("Address")
      .setDesc(`The folder name and the end of the URL: /${sec.folder}/…/ (lowercase letters, digits and hyphens). Needed for a Chinese title.`)
      .addText((t) => {
        slugInput = t;
        t.setPlaceholder("designing-a-bandgap").onChange((v) => { this.slug = v; this.slugEdited = v !== ""; });
        t.inputEl.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); this.submit(); } });
      });
    new Setting(contentEl).setName("Language").addDropdown((d) =>
      d.addOption("en", "English").addOption("zh", "中文").setValue(this.lang).onChange((v) => (this.lang = v))
    );
    new Setting(contentEl).addButton((b) => b.setButtonText("Create").setCta().onClick(() => this.submit()));
  }
  async submit() {
    const slug = slugify(this.slug || this.title);
    if (!this.title.trim()) return new Notice("Give it a title first.");
    if (!slug) return new Notice("Fill in the address: lowercase letters, digits and hyphens, e.g. my-first-chip.");
    const file = await this.plugin.createPage(this.kind, this.title.trim(), slug, this.lang);
    if (file) this.close();
  }
  onClose() { this.contentEl.empty(); }
}

class FilePicker extends FuzzySuggestModal {
  constructor(app, files, placeholder, onPick) {
    super(app);
    this.files = files;
    this.onPick = onPick;
    this.setPlaceholder(placeholder);
  }
  getItems() { return this.files; }
  getItemText(f) { return f.name; }
  onChooseItem(f) { this.onPick(f); }
}

class HugoSettingTab extends PluginSettingTab {
  constructor(app, plugin) { super(app, plugin); this.plugin = plugin; }
  display() {
    const { containerEl } = this;
    containerEl.empty();
    new Setting(containerEl)
      .setName("Hugo program")
      .setDesc("Name or full path of hugo, e.g. hugo, or C:\\Users\\you\\AppData\\Local\\Microsoft\\WinGet\\Links\\hugo.exe")
      .addText((t) => t.setValue(this.plugin.settings.hugoPath).onChange(async (v) => { this.plugin.settings.hugoPath = v.trim() || "hugo"; await this.plugin.saveSettings(); }));
    new Setting(containerEl)
      .setName("Open the browser when the preview starts")
      .addToggle((t) => t.setValue(this.plugin.settings.openBrowser).onChange(async (v) => { this.plugin.settings.openBrowser = v; await this.plugin.saveSettings(); }));
    new Setting(containerEl)
      .setName("Templates folder")
      .setDesc("Folder in the vault with Blog post.md, Interactive post.md and Project.md")
      .addText((t) => t.setValue(this.plugin.settings.templatesFolder).onChange(async (v) => { this.plugin.settings.templatesFolder = v.trim() || "_templates"; await this.plugin.saveSettings(); }));
  }
}

module.exports = class HugoSitePlugin extends Plugin {
  async onload() {
    this.settings = Object.assign({}, DEFAULTS, await this.loadData());
    this.server = null;
    this.serverUrl = null;
    this.addSettingTab(new HugoSettingTab(this.app, this));

    for (const kind of Object.keys(SECTIONS)) {
      this.addCommand({ id: `new-${kind}`, name: `New ${SECTIONS[kind].label.toLowerCase()}`, callback: () => new NewPageModal(this.app, this, kind).open() });
    }
    this.addRibbonIcon("file-plus-2", "Hugo: new blog post", () => new NewPageModal(this.app, this, "blog").open());

    this.addCommand({
      id: "add-translation",
      name: "Add translation of this note (English ⇄ Chinese)",
      checkCallback: (checking) => {
        const f = this.app.workspace.getActiveFile();
        if (!f || f.extension !== "md" || !translationName(f.name)) return false;
        if (!checking) this.addTranslation(f);
        return true;
      },
    });

    this.addCommand({ id: "insert-stl", name: "Insert 3D model (STL) from this folder", editorCallback: (ed, ctx) => this.insertFromFolder(ed, ctx, ["stl"], "Pick an STL file", (f) => `{{< stl src="${f.name}" caption="" >}}\n`) });
    this.addCommand({ id: "insert-embed", name: "Insert HTML page from this folder", editorCallback: (ed, ctx) => this.insertFromFolder(ed, ctx, ["html", "htm"], "Pick an HTML file", (f) => `{{< embed src="${f.name}" caption="" >}}\n`) });
    this.addCommand({
      id: "insert-callout",
      name: "Insert callout (note box)",
      editorCallback: (ed) => {
        const sel = ed.getSelection();
        const body = (sel || "Text").split("\n").map((l) => `> ${l}`).join("\n");
        ed.replaceSelection(`> [!note] Title\n${body}\n`);
      },
    });

    if (Platform.isDesktopApp) {
      this.status = this.addStatusBarItem();
      this.status.addClass("mod-clickable");
      this.status.onClickEvent(() => (this.server ? this.openCurrent() : this.startServer()));
      this.updateStatus();
      this.addRibbonIcon("globe", "Hugo: preview this note", () => this.openCurrent());
      this.addCommand({ id: "preview-start", name: "Start preview server (hugo server)", callback: () => this.startServer() });
      this.addCommand({ id: "preview-stop", name: "Stop preview server", callback: () => this.stopServer() });
      this.addCommand({ id: "preview-open", name: "Open this note on the preview site", callback: () => this.openCurrent() });
    }
  }

  onunload() { this.stopServer(true); }
  async saveSettings() { await this.saveData(this.settings); }

  // ---------- new pages ----------
  async createPage(kind, title, slug, lang) {
    const sec = SECTIONS[kind];
    const folder = normalizePath(`${sec.folder}/${slug}`);
    const path = normalizePath(`${folder}/${lang === "zh" ? "index.zh.md" : "index.md"}`);
    const vault = this.app.vault;
    if (vault.getAbstractFileByPath(folder) || vault.getAbstractFileByPath(`${sec.folder}/${slug}.md`)) {
      new Notice(`There is already a page at ${sec.folder}/${slug}. Choose another address.`);
      return null;
    }
    const tplPath = normalizePath(`${this.settings.templatesFolder}/${sec.template}.md`);
    const tpl = vault.getAbstractFileByPath(tplPath);
    let text = tpl instanceof TFile ? await vault.read(tpl) : `---\ntitle: "{{title}}"\ndate: {{date}}\ndraft: true\n---\n\n`;
    text = text.replace(/\{\{title\}\}/g, yamlString(title)).replace(/\{\{date(:[^}]*)?\}\}/g, today()).replace(/\{\{slug\}\}/g, slug);
    await vault.createFolder(folder).catch(() => {});
    const file = await vault.create(path, text);
    await this.app.workspace.getLeaf(false).openFile(file);
    new Notice(`Created ${path}. It is a draft until you untick “draft”.`);
    return file;
  }

  // ---------- translations ----------
  async addTranslation(file) {
    const t = translationName(file.name);
    const target = normalizePath(`${file.parent ? file.parent.path : ""}/${t.name}`);
    const existing = this.app.vault.getAbstractFileByPath(target);
    if (existing instanceof TFile) {
      await this.app.workspace.getLeaf("split").openFile(existing);
      return new Notice(`${t.name} already exists; opened it.`);
    }
    const copy = await this.app.vault.create(target, await this.app.vault.read(file));
    await this.app.fileManager.processFrontMatter(copy, (fm) => { fm.original = t.from; });
    await this.app.workspace.getLeaf("split").openFile(copy);
    new Notice(`Created ${t.name}. Translate the title, description and text; keep tags, dates and file names.`);
  }

  // ---------- shortcodes ----------
  insertFromFolder(editor, ctx, exts, placeholder, snippet) {
    const folder = ctx.file && ctx.file.parent;
    const files = folder ? folder.children.filter((f) => f instanceof TFile && exts.includes(f.extension.toLowerCase())) : [];
    if (!files.length) {
      return new Notice(`No ${exts[0].toUpperCase()} file next to this note. Drag one into its folder first (the note should be an index.md in its own folder).`);
    }
    const put = (f) => editor.replaceSelection(snippet(f));
    files.length === 1 ? put(files[0]) : new FilePicker(this.app, files, placeholder, put).open();
  }

  // ---------- preview ----------
  repoRoot() {
    const base = this.app.vault.adapter.getBasePath ? this.app.vault.adapter.getBasePath() : null;
    return base ? require("path").dirname(base) : null; // the vault is <repo>/content
  }
  updateStatus() {
    if (!this.status) return;
    this.status.setText(this.server ? (this.serverUrl ? "Hugo ● preview" : "Hugo ○ starting…") : "Hugo ○ preview off");
    this.status.setAttr("aria-label", this.server ? "Open this note on the preview site" : "Start the Hugo preview");
  }
  startServer() {
    if (this.server) { if (this.serverUrl) this.openCurrent(); return; }
    const root = this.repoRoot();
    if (!root) return new Notice("Can't find the site folder.");
    const { spawn } = require("child_process");
    let proc;
    try {
      proc = spawn(this.settings.hugoPath, ["server", "-D", "--navigateToChanged"], { cwd: root, windowsHide: true });
    } catch (e) {
      return new Notice(`Couldn't start Hugo: ${e.message}`);
    }
    this.server = proc;
    this.serverUrl = null;
    this.updateStatus();
    let log = "";
    const onData = (buf) => {
      const s = buf.toString();
      log = (log + s).slice(-4000);
      const m = s.match(/Web Server is available at (https?:\/\/[^\s]+?)\/?\s/);
      if (m && !this.serverUrl) {
        this.serverUrl = m[1].replace(/\/$/, "");
        this.updateStatus();
        new Notice("Hugo preview running. Pages reload as you save.");
        if (this.settings.openBrowser) this.openCurrent();
      }
      if (/^ERROR/m.test(s)) new Notice(`Hugo: ${s.match(/^ERROR.*$/m)[0].slice(0, 300)}`, 10000);
    };
    proc.stdout.on("data", onData);
    proc.stderr.on("data", onData);
    proc.on("error", (e) => {
      new Notice(e.code === "ENOENT"
        ? "Hugo isn't installed, or Obsidian can't find it. Install it (winget install Hugo.Hugo), restart Obsidian, or set its full path in Settings → Hugo site."
        : `Hugo: ${e.message}`, 12000);
      this.server = null; this.updateStatus();
    });
    proc.on("exit", (code) => {
      if (this.server === proc) {
        this.server = null; this.serverUrl = null; this.updateStatus();
        if (code) { new Notice(`Hugo stopped (code ${code}). Last output:\n${log.slice(-600)}`, 15000); console.log("[hugo-site]", log); }
      }
    });
  }
  stopServer(quiet) {
    if (!this.server) return quiet ? null : new Notice("The preview isn't running.");
    this.server.kill();
    this.server = null; this.serverUrl = null; this.updateStatus();
    if (!quiet) new Notice("Hugo preview stopped.");
  }
  openCurrent() {
    if (!this.server) return this.startServer();
    if (!this.serverUrl) return new Notice("Hugo is still starting…");
    const f = this.app.workspace.getActiveFile();
    window.open(this.serverUrl + (f ? this.urlFor(f) : "/"));
  }
  // The address Hugo gives a content file (enough for this site: no custom permalinks).
  urlFor(file) {
    if (file.extension !== "md") return "/";
    const fm = (this.app.metadataCache.getFileCache(file) || {}).frontmatter || {};
    const zh = /\.zh\.md$/.test(file.name);
    const prefix = zh ? "/zh" : "";
    if (fm.url) return prefix + ("/" + String(fm.url).replace(/^\/|\/$/g, "") + "/").replace("//", "/");
    let parts = file.path.replace(/(\.zh)?\.md$/, "").split("/");
    const last = parts[parts.length - 1];
    if (last === "index" || last === "_index") parts.pop();
    if (fm.slug && parts.length) parts[parts.length - 1] = String(fm.slug);
    parts = parts.map((p) => p.toLowerCase().replace(/\s+/g, "-"));
    return prefix + "/" + (parts.length ? parts.join("/") + "/" : "");
  }
};
