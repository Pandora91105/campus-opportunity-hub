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

const editor = new Editor({
  element: $("#editor"),
  extensions: [StarterKit, Underline, TextStyle, Color, FontFamily, FontSize,
    TextAlign.configure({ types: ["heading", "paragraph"] })],
  content: window.POST.isi,
});
const c = () => editor.chain().focus();

document.querySelectorAll("[data-cmd]").forEach(b => b.onclick = () => c()[b.dataset.cmd]().run());
document.querySelectorAll("[data-align]").forEach(b => b.onclick = () => c().setTextAlign(b.dataset.align).run());
$("#font").onchange = e => c().setFontFamily(e.target.value).run();
$("#size").onchange = e => c().setMark("textStyle", { fontSize: e.target.value + "px" }).run();
$("#warna").oninput = e => c().setColor(e.target.value).run();
$("#bukaSetting").onclick = () => $("#setting").hidden = !$("#setting").hidden;
$("#blok").onchange = e => {
  const v = e.target.value;
  if (v === "h2") c().toggleHeading({ level: 2 }).run();
  if (v === "ul") c().toggleBulletList().run();
  if (v === "ol") c().toggleOrderedList().run();
  if (v === "hr") c().setHorizontalRule().run();
  e.target.value = "";
};

const tombol = document.querySelectorAll("[data-simpan]");
tombol.forEach(b => b.onclick = async () => {
  tombol.forEach(t => t.disabled = true);
  try {
    const r = await fetch("/api/post" + (window.POST.id ? "/" + window.POST.id : ""), {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ aksi: b.dataset.simpan, judul: $("#judul").value,
        isi: editor.getHTML(), ringkasan: $("#ringkasan").value,
        thumbnail: $("#thumbnail").value }),
    });
    const hasil = await r.json();
    if (!r.ok) throw new Error(hasil.error);
    if (b.dataset.simpan === "upload") return location.assign("/post");
    window.POST.id = hasil.id;
    history.replaceState(null, "", `/post/${hasil.id}/edit`);
    $("#pesan").textContent = "Draft tersimpan.";
  } catch (e) {
    $("#pesan").textContent = e.message || "Gagal menyimpan, coba lagi.";
  }
  tombol.forEach(t => t.disabled = false);
});
