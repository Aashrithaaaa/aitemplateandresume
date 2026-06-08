// import { useEffect, useState } from "react";
// import {
//   BrowserRouter as Router,
//   Routes,
//   Route,
//   Navigate,
// } from "react-router-dom";

// import Navbar from "./components/Navbar";
// import ChatPanel from "./components/ChatPanel";
// import Preview from "./components/Preview";
// import Sidebar from "./components/Sidebar";
// import Landing from "./components/Landing";
// import TemplatePage from "./pages/TemplatePage";
// import AboutUs from "./pages/AboutUs";

// import Login from "./auth/Login";
// import Signup from "./auth/Signup";

// /* ⭐ Resume Feature Imports (ADDED) */
// import Resume_gen from "./components/Resume_gen";
// import Reusme_Template from "./components/Resume_Templates";
// import Minimal_Resume from "./pages/Minimal_Resume";

// import "./App.css";

// function RequireAuth({ children }) {
//   const token = localStorage.getItem("token");
//   if (!token) return <Navigate to="/login" replace />;
//   return children;
// }

// function MainApp() {
//   const [sessions, setSessions] = useState([]);
//   const [activeSessionId, setActiveSessionId] = useState(null);
//   const [documentsBySession, setDocumentsBySession] = useState({});
//   const [sidebarOpen, setSidebarOpen] = useState(true);
//   const [showDownloadPopup, setShowDownloadPopup] = useState(false);
//   const [firstLoadDone, setFirstLoadDone] = useState(false);
//   const [isLoaded, setIsLoaded] = useState(false);

//   /* =========================
//      LOAD HISTORY
//   ========================= */
//   useEffect(() => {
//     const loadHistory = async () => {
//       try {
//         const token = localStorage.getItem("token");

//         const res = await fetch("http://localhost:8000/chat/history", {
//           headers: {
//             Authorization: `Bearer ${token}`,
//           },
//         });

//         if (res.status === 401) {
//           alert("Session expired. Please login again ❌");
//           localStorage.clear();
//           window.location.href = "/login";
//           return;
//         }

//         if (!res.ok) {
//           setSessions([]);
//           return;
//         }

//         const data = await res.json();

//         if (!Array.isArray(data)) {
//           setSessions([]);
//           return;
//         }

//         const formatted = data.map((chat) => ({
//           id: chat.chat_id,
//           title: chat.title || "Document",
//         }));

//         setSessions(formatted);

//         if (formatted.length > 0) {
//           setActiveSessionId(formatted[0].id);
//         }

//       } catch (err) {
//         console.error("History error:", err);
//         setSessions([]);
//       }
//     };

//     loadHistory();
//   }, []);

//   /* =========================
//      NEW CHAT
//   ========================= */
//   const handleNewChat = async () => {
//     try {
//       const token = localStorage.getItem("token");

//       const res = await fetch("http://localhost:8000/chat/new", {
//         method: "POST",
//         headers: {
//           "Content-Type": "application/json",
//           Authorization: `Bearer ${token}`,
//         },
//       });

//       if (res.status === 401) {
//         alert("Session expired. Please login again ❌");
//         localStorage.clear();
//         window.location.href = "/login";
//         return;
//       }

//       if (!res.ok) {
//         alert("Failed to create chat ❌");
//         return;
//       }

//       const data = await res.json();
//       const chatId = data.chat_id;

//       setSessions((p) => [
//         { id: chatId, title: "New Document" },
//         ...p,
//       ]);

//       setActiveSessionId(chatId);
//       setDocumentsBySession((p) => ({ ...p, [chatId]: [] }));

//     } catch (err) {
//       console.error(err);
//       alert("Error creating chat ❌");
//     }
//   };

//   /* =========================
//      DOCUMENT UPDATE
//   ========================= */
//   const handleUpdateDocument = (updater) => {
//     setDocumentsBySession((prev) => {
//       const updated =
//         typeof updater === "function"
//           ? updater(prev[activeSessionId] || [])
//           : updater;

//       return {
//         ...prev,
//         [activeSessionId]: updated,
//       };
//     });
//   };

//   const handleUpdateSection = (index, newContent) => {
//     setDocumentsBySession((prev) => ({
//       ...prev,
//       [activeSessionId]: prev[activeSessionId].map((sec, i) =>
//         i === index ? { ...sec, content: newContent } : sec
//       ),
//     }));
//   };

//   const activeSections = documentsBySession[activeSessionId] || [];

//   /* =========================
//      AUTO-SAVE TO MONGO
//   ========================= */
//   useEffect(() => {
//     if (!activeSessionId || !firstLoadDone) return;
//     if (!activeSections || activeSections.length === 0) return;
    
//     console.log("🔥 SAVING:", activeSections);

//     fetch("http://localhost:8000/save_document", {
//       method: "POST",
//       headers: {
//         "Content-Type": "application/json",
//       },
//       body: JSON.stringify({
//         session_id: activeSessionId,
//         sections: activeSections,
//       }),
//     })
//       .then(() => console.log("✅ SAVED TO MONGO"))
//       .catch(() => console.log("❌ SAVE FAILED"));
//   }, [JSON.stringify(activeSections), activeSessionId, firstLoadDone]);

//   /* =========================
//      LOAD DOCUMENT FROM MONGO
//   ========================= */
//   useEffect(() => {
//     setIsLoaded(false);
//     const loadDocument = async () => {
//       if (!activeSessionId) return;

//       const res = await fetch(
//         `http://localhost:8000/get_document/${activeSessionId}`
//       );

//       const data = await res.json();

//       setDocumentsBySession((prev) => ({
//         ...prev,
//         [activeSessionId]: data || [],
//       }));

//       setIsLoaded(true);
//       setFirstLoadDone(true);
//     };

//     loadDocument();
//   }, [activeSessionId]);

//   /* =========================
//      DOWNLOAD DIRECT
//   ========================= */
//   const downloadDirect = async () => {
//     try {
//       if (!activeSections || activeSections.length === 0) {
//         alert("No content to download ❌");
//         return;
//       }

//       const defaultTemplate = {
//         font: "Helvetica",
//         bodySize: 11,
//         lineHeight: 1.4,
//         margin: 50,
//         border: false,
//       };

//       const res = await fetch("http://localhost:8000/export_pdf_template", {
//         method: "POST",
//         headers: {
//           "Content-Type": "application/json",
//         },
//         body: JSON.stringify({
//           sections: activeSections,
//           template: defaultTemplate,
//         }),
//       });

//       if (!res.ok) {
//         alert("Download failed ❌");
//         return;
//       }

//       const blob = await res.blob();
//       window.open(URL.createObjectURL(blob));
//       setShowDownloadPopup(false);

//     } catch (err) {
//       console.error(err);
//       alert("Download error ❌");
//     }
//   };

//   /* =========================
//      TEMPLATE FLOW
//   ========================= */
//   const goToTemplates = () => {
//     if (!activeSections || activeSections.length === 0) {
//       alert("Generate content first ❌");
//       return;
//     }

//     localStorage.setItem("tg_sections", JSON.stringify(activeSections));

//     const htmlContent = activeSections
//       .map(
//         (sec) => `
//           <h2>${sec.section}</h2>
//           <p>${sec.content}</p>
//           ${(sec.images || [])
//             .map((img) => `<img src="${img.url}" />`)
//             .join("")}
//         `
//       )
//       .join("");

//     localStorage.setItem("tg_download_html", htmlContent);
//     window.location.href = "/templates";
//   };

//   return (
//     <>
//       <Navbar />

//       <div className="app-shell">
//         <Sidebar
//           open={sidebarOpen}
//           onToggle={() => setSidebarOpen(!sidebarOpen)}
//           sessions={sessions}
//           activeSessionId={activeSessionId}
//           onSelectSession={setActiveSessionId}
//           onNewChat={handleNewChat}
//         />

//         <main className="app-main">
//           {!activeSessionId ? (
//             <Landing onNewChat={handleNewChat} />
//           ) : (
//             <div className="workspace">
//               <div className="workspace-left">
//                 <div className="workspace-left-header">
//                   <h2>Live Preview</h2>
//                   <button
//                     onClick={() => setShowDownloadPopup(true)}
//                     className="download-btn"
//                   >
//                     ⬇ Download
//                   </button>
//                 </div>

//                 <Preview
//                   sections={activeSections}
//                   onUpdateSection={handleUpdateSection}
//                 />
//               </div>

//               <ChatPanel
//                 sessionId={activeSessionId}
//                 onUpdateDocument={handleUpdateDocument}
//               />
//             </div>
//           )}
//         </main>
//       </div>

//       {showDownloadPopup && (
//         <div className="download-modal-overlay">
//           <div className="download-modal">
//             <h3>Select Option</h3>
//             <button onClick={downloadDirect}>Download Now</button>
//             <button onClick={goToTemplates}>Choose Template</button>
//             <button onClick={() => setShowDownloadPopup(false)}>Cancel</button>
//           </div>
//         </div>
//       )}
//     </>
//   );
// }

// export default function App() {
//   return (
//     <Router>
//       <Routes>
//         <Route path="/login" element={<Login />} />
//         <Route path="/signup" element={<Signup />} />
//         <Route path="/templates" element={<TemplatePage />} />
//         <Route path="/resume" element={<Resume_gen />} />
//         <Route path="/about" element={<AboutUs />} />
//         <Route path="/resumeTemplate" element={<Reusme_Template />} />
//         <Route path="/minimal" element={<Minimal_Resume />} />
//         <Route
//           path="/"
//           element={
//             <RequireAuth>
//               <MainApp />
//             </RequireAuth>
//           }
//         />
//       </Routes>
//     </Router>
//   );
// }
















import { useEffect, useState } from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import Navbar from "./components/Navbar";
import ChatPanel from "./components/ChatPanel";
import Preview from "./components/Preview";
import Sidebar from "./components/Sidebar";
import Landing from "./components/Landing";
import TemplatePage from "./pages/TemplatePage";
import AboutUs from "./pages/AboutUs";

import Login from "./auth/Login";
import Signup from "./auth/Signup";

/* ⭐ Resume Feature Imports (ADDED) */
import Resume_gen from "./components/Resume_gen";
import Reusme_Template from "./components/Resume_Templates";
import Minimal_Resume from "./pages/Minimal_Resume";

import "./App.css";

function RequireAuth({ children }) {
  const token = localStorage.getItem("token");
  if (!token) return <Navigate to="/login" replace />;
  return children;
}

function MainApp() {
  const [sessions, setSessions] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [documentsBySession, setDocumentsBySession] = useState({});
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [showDownloadPopup, setShowDownloadPopup] = useState(false);
  const [firstLoadDone, setFirstLoadDone] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);

  /* =========================
     LOAD HISTORY
  ========================= */
  useEffect(() => {
    const loadHistory = async () => {
      try {
        const token = localStorage.getItem("token");

        const res = await fetch("http://localhost:8000/chat/history", {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        if (res.status === 401) {
          alert("Session expired. Please login again ❌");
          localStorage.clear();
          window.location.href = "/login";
          return;
        }

        if (!res.ok) {
          setSessions([]);
          return;
        }

        const data = await res.json();

        if (!Array.isArray(data)) {
          setSessions([]);
          return;
        }

        const formatted = data.map((chat) => ({
          id: chat.chat_id,
          title: chat.title || "Document",
        }));

        setSessions(formatted);

        if (formatted.length > 0) {
          setActiveSessionId(formatted[0].id);
        }

      } catch (err) {
        console.error("History error:", err);
        setSessions([]);
      }
    };

    loadHistory();
  }, []);

  /* =========================
     NEW CHAT
  ========================= */
  const handleNewChat = async (name) => {
  try {
    const token = localStorage.getItem("token");

    const res = await fetch("http://localhost:8000/chat/new", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        title: name   // ✅ send to backend
      }),
    });

    if (res.status === 401) {
      alert("Session expired. Please login again ❌");
      localStorage.clear();
      window.location.href = "/login";
      return;
    }

    if (!res.ok) {
      alert("Failed to create chat ❌");
      return;
    }

    const data = await res.json();
    const chatId = data.chat_id;

    setSessions((p) => [
      { id: chatId, title: name },   // ✅ use user input
      ...p,
    ]);

    setActiveSessionId(chatId);
    setDocumentsBySession((p) => ({ ...p, [chatId]: [] }));

  } catch (err) {
    console.error(err);
    alert("Error creating chat ❌");
  }
};
  
  /* =========================
     DOCUMENT UPDATE
  ========================= */
  const handleUpdateDocument = (updater) => {
    setDocumentsBySession((prev) => {
      const updated =
        typeof updater === "function"
          ? updater(prev[activeSessionId] || [])
          : updater;

      return {
        ...prev,
        [activeSessionId]: updated,
      };
    });
  };

  const handleUpdateSection = (index, newContent) => {
    setDocumentsBySession((prev) => ({
      ...prev,
      [activeSessionId]: prev[activeSessionId].map((sec, i) =>
        i === index ? { ...sec, content: newContent } : sec
      ),
    }));
  };

  const activeSections = documentsBySession[activeSessionId] || [];

  /* =========================
     AUTO-SAVE TO MONGO
  ========================= */
  useEffect(() => {
    if (!activeSessionId || !firstLoadDone) return;
    if (!activeSections || activeSections.length === 0) return;
    
    console.log("🔥 SAVING:", activeSections);

    fetch("http://localhost:8000/save_document", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        session_id: activeSessionId,
        sections: activeSections,
      }),
    })
      .then(() => console.log("✅ SAVED TO MONGO"))
      .catch(() => console.log("❌ SAVE FAILED"));
  }, [JSON.stringify(activeSections), activeSessionId, firstLoadDone]);

  /* =========================
     LOAD DOCUMENT FROM MONGO
  ========================= */
  useEffect(() => {
    setIsLoaded(false);
    const loadDocument = async () => {
      if (!activeSessionId) return;

      const res = await fetch(
        `http://localhost:8000/get_document/${activeSessionId}`
      );

      const data = await res.json();

      setDocumentsBySession((prev) => ({
        ...prev,
        [activeSessionId]: data || [],
      }));

      setIsLoaded(true);
      setFirstLoadDone(true);
    };

    loadDocument();
  }, [activeSessionId]);

  /* =========================
     DOWNLOAD DIRECT
  ========================= */
  const downloadDirect = async () => {
    try {
      if (!activeSections || activeSections.length === 0) {
        alert("No content to download ❌");
        return;
      }

      const defaultTemplate = {
        font: "Helvetica",
        bodySize: 11,
        lineHeight: 1.4,
        margin: 50,
        border: false,
      };

      const res = await fetch("http://localhost:8000/export_pdf_template", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          sections: activeSections,
          template: defaultTemplate,
        }),
      });

      if (!res.ok) {
        alert("Download failed ❌");
        return;
      }

      const blob = await res.blob();
      window.open(URL.createObjectURL(blob));
      setShowDownloadPopup(false);

    } catch (err) {
      console.error(err);
      alert("Download error ❌");
    }
  };

  /* =========================
     TEMPLATE FLOW
  ========================= */
  const goToTemplates = () => {
    if (!activeSections || activeSections.length === 0) {
      alert("Generate content first ❌");
      return;
    }

    localStorage.setItem("tg_sections", JSON.stringify(activeSections));

    const htmlContent = activeSections
      .map(
        (sec) => `
          <h2>${sec.section}</h2>
          <p>${sec.content}</p>
          ${(sec.images || [])
            .map((img) => `<img src="${img.url}" />`)
            .join("")}
        `
      )
      .join("");

    localStorage.setItem("tg_download_html", htmlContent);
    window.location.href = "/templates";
  };

  return (
    <>
      <Navbar />

      <div className="app-shell">
        <Sidebar
          open={sidebarOpen}
          onToggle={() => setSidebarOpen(!sidebarOpen)}
          sessions={sessions}
          activeSessionId={activeSessionId}
          onSelectSession={setActiveSessionId}
          onNewChat={handleNewChat}
        />

        <main className="app-main">
          {!activeSessionId ? (
            <Landing onNewChat={handleNewChat} />
          ) : (
            <div className="workspace">
              <div className="workspace-left">
                <div className="workspace-left-header">
                  <h2>Live Preview</h2>
                  <button
                    onClick={() => setShowDownloadPopup(true)}
                    className="download-btn"
                  >
                    ⬇ Download
                  </button>
                </div>

                <Preview
                  sections={activeSections}
                  onUpdateSection={handleUpdateSection}
                />
              </div>

              <ChatPanel
                sessionId={activeSessionId}
                onUpdateDocument={handleUpdateDocument}
              />
            </div>
          )}
        </main>
      </div>

      {showDownloadPopup && (
        <div className="download-modal-overlay">
          <div className="download-modal">
            <h3>Select Option</h3>
            <button onClick={downloadDirect}>Download Now</button>
            <button onClick={goToTemplates}>Choose Template</button>
            <button onClick={() => setShowDownloadPopup(false)}>Cancel</button>
          </div>
        </div>
      )}
    </>
  );
}

export default function App() {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/templates" element={<TemplatePage />} />
        <Route path="/resume" element={<Resume_gen />} />
        <Route path="/about" element={<AboutUs />} />
        <Route path="/resumeTemplate" element={<Reusme_Template />} />
        <Route path="/minimal" element={<Minimal_Resume />} />
        <Route
          path="/"
          element={
            <RequireAuth>
              <MainApp />
            </RequireAuth>
          }
        />
      </Routes>
    </Router>
  );
}