import { useEffect, useState, useCallback } from "react";
import { EditorContent, useEditor } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import { TextStyle } from "@tiptap/extension-text-style";
import { FontFamily } from "@tiptap/extension-font-family";
import { FontSize } from "@tiptap/extension-font-size";
import Color from "@tiptap/extension-color";
import Highlight from "@tiptap/extension-highlight";
import Underline from "@tiptap/extension-underline";
import TextAlign from "@tiptap/extension-text-align";
import "./RichEditor.css";

export default function RichEditor({ content, onChange }) {
  const [menu, setMenu] = useState(null);

  const editor = useEditor({
    extensions: [
      StarterKit,
      TextStyle,
      FontFamily,    // ✅ official font family support
      FontSize,      // ✅ official font size support
      Color,
      Highlight.configure({ multicolor: true }),
      Underline,
      TextAlign.configure({ types: ["heading", "paragraph"] }),
    ],
    content: content || "<p>Start typing...</p>",
    onUpdate({ editor }) {
      onChange(editor.getHTML());
    },
  });

  const updateMenuPosition = useCallback(() => {
    if (!editor) return;
    const { view } = editor;
    const { from, to, empty } = view.state.selection;
    if (empty || from === to) {
      setMenu(null);
      return;
    }
    const start = view.coordsAtPos(from);
    const end = view.coordsAtPos(to);
    setMenu({
      top: Math.min(start.top, end.top) + 25,  // below selection
      left: (start.left + end.left) / 2,
    });
  }, [editor]);

  useEffect(() => {
    if (!editor) return;
    const handler = () => setTimeout(updateMenuPosition, 10);
    editor.on("selectionUpdate", handler);
    editor.on("focus", handler);
    return () => {
      editor.off("selectionUpdate", handler);
      editor.off("focus", handler);
    };
  }, [editor, updateMenuPosition]);

  if (!editor) return null;

  return (
    <div className="rich-editor">
      {menu && (
        <div
          className="floating-toolbar"
          style={{ top: menu.top, left: menu.left }}
          onMouseDown={(e) => e.preventDefault()}
        >
          {/* Font dropdown */}
          <select
            onChange={(e) => editor.chain().focus().setFontFamily(e.target.value).run()}
            defaultValue=""
          >
            <option value="" disabled>Font</option>
            <option value="Arial">Arial</option>
            <option value="Times New Roman">Times New Roman</option>
            <option value="Georgia">Georgia</option>
            <option value="Courier New">Courier New</option>
            <option value="Verdana">Verdana</option>
          </select>

          {/* Size dropdown */}
          <select
            onChange={(e) => editor.chain().focus().setFontSize(e.target.value).run()}
            defaultValue=""
          >
            <option value="" disabled>Size</option>
            <option value="12px">12px</option>
            <option value="14px">14px</option>
            <option value="16px">16px</option>
            <option value="18px">18px</option>
            <option value="20px">20px</option>
            <option value="24px">24px</option>
            <option value="28px">28px</option>
          </select>

          <div className="divider" />

          <button onClick={() => editor.chain().focus().toggleBold().run()}>
            <b>B</b>
          </button>
          <button onClick={() => editor.chain().focus().toggleItalic().run()}>
            <i>I</i>
          </button>
          <button onClick={() => editor.chain().focus().toggleUnderline().run()}>
            <u>U</u>
          </button>

          <div className="divider" />

          <button onClick={() => editor.chain().focus().toggleHeading({ level: 1 }).run()}>
            H1
          </button>
          <button onClick={() => editor.chain().focus().toggleHeading({ level: 2 }).run()}>
            H2
          </button>

          <div className="divider" />

          <button onClick={() => editor.chain().focus().setTextAlign("left").run()}>
            ←
          </button>
          <button onClick={() => editor.chain().focus().setTextAlign("center").run()}>
            ↔
          </button>
          <button onClick={() => editor.chain().focus().setTextAlign("right").run()}>
            →
          </button>

          <div className="divider" />

          <input
            type="color"
            onChange={(e) => editor.chain().focus().setColor(e.target.value).run()}
            title="Text color"
          />
          <input
            type="color"
            onChange={(e) =>
              editor.chain().focus().toggleHighlight({ color: e.target.value }).run()
            }
            title="Highlight color"
          />
        </div>
      )}
      <div className="editor-wrapper">
        <EditorContent editor={editor} />
      </div>
    </div>
  );
}