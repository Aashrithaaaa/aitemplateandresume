import React from "react";
import RichEditor from "./RichEditor";

export default function Preview({ sections, onUpdateSection, setEditor }) {
  if (!Array.isArray(sections)) return null;

  if (sections.length === 0) {
    return (
      <div className="doc-page doc-page-empty">
        <p>Start by uploading files and generating content.</p>
      </div>
    );
  }

  return (
    <div className="doc-scroll">
      <div className="doc-page">
        {sections.map((sec, i) => (
          <div key={i} style={{ marginBottom: 16 }}>

            {/* ⭐ HEADING */}
            <h2 className="doc-heading">{sec.section}</h2>

            {/* ⭐ IMAGE SECTION (ONLY IMAGE, NO TEXT) */}
            {sec.section === "Image" &&
              Array.isArray(sec.images) &&
              sec.images.map((img, idx) => (
                <div key={idx} style={{ marginTop: 12 }}>
                  <img
                    src={img.url}
                    alt={img.name}
                    style={{
                      maxWidth: "100%",
                      borderRadius: 8,
                      border: "1px solid #e5e7eb",
                    }}
                  />
                </div>
              ))}

            {/* ⭐ TEXT (ONLY FOR NON-IMAGE SECTIONS) */}
            {sec.section !== "Image" && sec.content && (
              <RichEditor
                content={sec.content}
                onChange={(html) => onUpdateSection(i, html)}
                setEditor={setEditor}
              />
            )}

            {/* ⭐ IMAGES FOR NORMAL SECTIONS */}
            {sec.section !== "Image" &&
              Array.isArray(sec.images) &&
              sec.images.map((img, idx) => (
                <div key={idx} style={{ marginTop: 12 }}>
                  <img
                    src={img.url}
                    alt={img.name}
                    style={{
                      maxWidth: "100%",
                      borderRadius: 8,
                      border: "1px solid #e5e7eb",
                    }}
                  />
                </div>
              ))}

          </div>
        ))}
      </div>
    </div>
  );
}