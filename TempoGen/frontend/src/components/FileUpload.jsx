// import axios from "axios";

// export default function FileUpload() {

//   const uploadFiles = async (e) => {
//     const files = e.target.files;
//     if (!files.length) return;

//     const formData = new FormData();
//     for (let f of files) {
//       formData.append("files", f);
//     }

//     await axios.post("http://127.0.0.1:8000/upload_files", formData);
//     alert("Files uploaded successfully");
//   };

//   return (
//     <div style={{ padding: "20px", borderBottom: "1px solid #ccc" }}>
//       <input type="file" multiple onChange={uploadFiles} />
//     </div>
//   );
// }


import axios from "axios";

export default function FileUpload({ editor }) {

  const uploadFiles = async (e) => {
    const files = e.target.files;
    if (!files.length) return;

    const formData = new FormData();

    for (let f of files) {
      formData.append("files", f);
    }

    try {
      // ✅ upload to backend (same as your old code)
      await axios.post("http://127.0.0.1:8000/upload_files", formData);

      // ✅ insert image into editor (OLD WORKING METHOD)
      for (let f of files) {
        const imageUrl = URL.createObjectURL(f);

        if (editor) {
          editor
            .chain()
            .focus()
            .insertContent(
              `<img src="${imageUrl}" style="max-width:100%; margin:10px 0;" />`
            )
            .run();
        }
      }

      alert("Files uploaded & inserted!");

    } catch (err) {
      console.error("Upload error:", err);
      alert("Upload failed");
    }
  };

  return (
    <div style={{ padding: "20px", borderBottom: "1px solid #ccc" }}>
      <input type="file" multiple onChange={uploadFiles} />
    </div>
  );
}