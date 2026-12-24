import { Editor, Extension } from "https://esm.sh/@tiptap/core@2.11.5";
import StarterKit from "https://esm.sh/@tiptap/starter-kit@2.11.5";
import Underline from "https://esm.sh/@tiptap/extension-underline@2.11.5";
import TextAlign from "https://esm.sh/@tiptap/extension-text-align@2.11.5";
import TextStyle from "https://esm.sh/@tiptap/extension-text-style@2.11.5";
import Color from "https://esm.sh/@tiptap/extension-color@2.11.5";
import FontFamily from "https://esm.sh/@tiptap/extension-font-family@2.11.5";

const $ = s => document.querySelector(s);

// Tiptap 2 belum punya ukuran font bawaan
const FontSize = Extension.create({
  name: "fontSize",
  addGlobalAttributes() {
    return [{ types: ["textStyle"], attributes: { fontSize: {
      default: null,
      parseHTML: el => el.style.fontSize || null,
      renderHTML: a => a.fontSize ? { style: `font-size: ${a.fontSize}` } : {},
    }}}];
  },
});

const mount = document.createElement("div");
const editor = new Editor({
  element: mount,
  extensions: [StarterKit, Underline, TextStyle, Color, FontFamily, FontSize,
    TextAlign.configure({ types: ["heading", "paragraph"] })],
  content: $("#editor").innerHTML,
  editorProps: { attributes: { "aria-label": "Isi lowongan", role: "textbox" } },
});
$("#editor").replaceWith(mount);
mount.id = "editor";
window.bacaIsi = () => editor.getHTML();
$("#toolbar").classList.add("ready");
const c = () => editor.chain().focus();

document.querySelectorAll("[data-cmd]").forEach(b => b.onclick = () => c()[b.dataset.cmd]().run());
document.querySelectorAll("[data-align]").forEach(b => b.onclick = () => c().setTextAlign(b.dataset.align).run());
$("#font").onchange = e => c().setFontFamily(e.target.value).run();
$("#size").onchange = e => c().setMark("textStyle", { fontSize: e.target.value + "px" }).run();
$("#warna").oninput = e => c().setColor(e.target.value).run();

$("#blok").onchange = e => {
  const v = e.target.value;
  if (v === "h2") c().toggleHeading({ level: 2 }).run();
  if (v === "ul") c().toggleBulletList().run();
  if (v === "ol") c().toggleOrderedList().run();
  if (v === "hr") c().setHorizontalRule().run();
  e.target.value = "";
};
