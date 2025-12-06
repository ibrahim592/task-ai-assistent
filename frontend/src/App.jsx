import { useState, useEffect } from 'react';
import axios from 'axios';
import { Terminal, Activity, Zap, CheckCircle, Clock } from 'lucide-react';
import './App.css';

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [input, setInput] = useState("");
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [logs, setLogs] = useState(["[SYSTEM] Connection established.", "[AGENT] Waiting for command..."]);

  // Fetch tasks on load
  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const res = await axios.get(`${API_URL}/tasks`);
      setTasks(res.data);
    } catch (err) {
      console.error("Backend offline?", err);
      addLog("[ERROR] Cannot connect to Backend Agent.");
    }
  };

  const addLog = (msg) => {
    setLogs(prev => [`[${new Date().toLocaleTimeString()}] ${msg}`, ...prev]);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input) return;

    setLoading(true);
    addLog(`USER INPUT: "${input}"`);
    addLog("AGENTS: Parsing intent with GPT-4o...");

    try {
      const res = await axios.post(`${API_URL}/add-task`, { user_command: input });
      addLog(`SUCCESS: Scheduled "${res.data.task.title}" for ${new Date(res.data.task.deadline).toLocaleTimeString()}`);
      setInput("");
      fetchTasks();
    } catch (err) {
      addLog("ERROR: Agent failed to process request.");
    } finally {
      setLoading(false);
    }
  };
  const completeTask = async (id) => {
  try {
    await axios.delete(`${API_URL}/tasks/${id}`);
    fetchTasks(); // Refresh list immediately
    addLog(`COMPLETED: Task ${id.slice(0,4)}...`);
  } catch (err) {
    console.error(err);
  }
};

  return (
    <div className="dashboard">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <Zap size={28} color="#4f46e5" fill="#4f46e5" />
          <h2>NudgeAI</h2>
        </div>
        
        <div className="metrics-container">
          <div className="metric-card">
            <h3>Active Nudges</h3>
            <p className="metric-value">{tasks.filter(t => t.status === 'pending').length}</p>
          </div>
          <div className="metric-card">
            <h3>Productivity</h3>
            <p className="metric-value">94%</p>
          </div>
        </div>

        <div className="nav-links">
          <div className="nav-item active"><Activity size={18} /> Dashboard</div>
          <div className="nav-item"><Terminal size={18} /> Logs</div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        <header>
          <div>
            <h1>Command Center</h1>
            <p className="subtitle">Agentic Task Orchestration</p>
          </div>
          <div className="status-badge">
            <div className="pulse-dot"></div> System Online
          </div>
        </header>

        {/* Input Section */}
        <section className="input-section">
          <form onSubmit={handleSubmit} className="ai-form">
            <input 
              type="text" 
              placeholder="e.g., 'Remind me to call the investor in 20 minutes'" 
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
            />
            <button type="submit" disabled={loading}>
              {loading ? "Processing..." : "Activate Agent"}
            </button>
          </form>
          {loading && <div className="loading-bar"></div>}
        </section>

        {/* Split Layout */}
        <div className="split-view">
          
          {/* Left: Task Cards */}
          <div className="panel tasks-panel">
            <div className="panel-header">
              <h3><Activity size={16} /> Active Tasks</h3>
            </div>
            <div className="task-list">
              {tasks.length === 0 && <div className="empty-state">No active tasks. You are free! 🎉</div>}
              
              {[...tasks].reverse().map(task => (
                <div key={task.id} className="task-card">
                  <div className="card-top">
                    <h4>{task.title}</h4>
                    <span className="time-badge">
                      <Clock size={12} />
                      {new Date(task.deadline).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                    </span>
                  </div>
                  <div className="card-bottom">
                    <span className="task-id">ID: {task.id.slice(0,8)}</span>
                    <button className="check-btn" onClick={() => completeTask(task.id)}>
                         <CheckCircle size={16} />
                       </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Right: Agent Logs */}
          <div className="panel logs-panel">
             <div className="panel-header">
              <h3><Terminal size={16} /> Agent Reasoning</h3>
            </div>
            <div className="terminal-window">
              {logs.map((log, i) => (
                <div key={i} className="log-line">
                  <span className="log-arrow">{'>'}</span> {log}
                </div>
              ))}
            </div>
          </div>

        </div>
      </main>
    </div>
  );
}

export default App;