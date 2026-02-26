import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';

const App = () => {
    const [messages, setMessages] = useState([
        { text: "Welcome! Please select a mode: type '/chat' or '/tabular' to begin.", sender: 'bot' }
    ]);
    const [input, setInput] = useState('');
    const [mode, setMode] = useState(null);
    const [isTyping, setIsTyping] = useState(false);
    const scrollRef = useRef();

    useEffect(() => { scrollRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages, isTyping]);

    const handleSend = async () => {
        const text = input.trim();
        if (!text) return;

        // Mode Switching Logic
        if (text.toLowerCase() === '/chat') {
            setMode('chat');
            setMessages([...messages, { text, sender: 'user' }, { text: "Switched to Chat Mode!", sender: 'bot' }]);
            setInput(''); return;
        }
        if (text.toLowerCase() === '/tabular') {
            setMode('tabular');
            setMessages([...messages, { text, sender: 'user' }, { text: "Switched to Tabular Mode!", sender: 'bot' }]);
            setInput(''); return;
        }

        if (!mode) {
            setMessages([...messages, { text, sender: 'user' }, { text: "Invalid mode. Please type /chat or /tabular first.", sender: 'bot' }]);
            setInput(''); return;
        }

        // Standard Query
        setMessages(prev => [...prev, { text, sender: 'user' }]);
        setInput('');
        setIsTyping(true);

        try {
            const res = await axios.post('http://localhost:8000/ask', { question: text, mode: mode });
            setMessages(prev => [...prev, { 
                text: res.data.answer, 
                data: res.data.data, 
                type: res.data.type, 
                sender: 'bot' 
            }]);
        } catch (err) {
            setMessages(prev => [...prev, { text: "System Error. Check backend.", sender: 'bot' }]);
        } finally {
            setIsTyping(false);
        }
    };

    return (
      <div className="flex justify-center h-screen bg-slate-200 font-sans overflow-hidden">
          <div className="flex flex-col w-full max-w-3xl bg-white shadow-2xl border-x border-slate-300">
              <div className="p-4 bg-indigo-700 text-white flex justify-between items-center shadow-md z-10">
                  <h1 className="font-bold text-lg">NL2SQL Database Assistant</h1>
                  <span className="text-[10px] bg-indigo-900 px-2 py-1 rounded-full uppercase tracking-wider">
                      Mode: {mode || 'Not Set'}
                  </span>
              </div>

              <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-slate-50">
                  {messages.map((m, i) => (
                      <div key={i} className={`flex ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
                          <div className={`
                              p-3 rounded-2xl shadow-sm transition-all
                              ${m.sender === 'user' 
                                  ? 'bg-indigo-600 text-white rounded-tr-none ml-12' 
                                  : 'bg-white border border-slate-200 text-slate-800 rounded-tl-none mr-12 min-w-[200px] w-auto max-w-[95%]'}
                          `}>
                              {m.type === 'tabular' ? (
                                  <div className="w-full">
                                      <p className="text-[10px] font-bold text-indigo-500 mb-1 uppercase tracking-tighter">Query Result</p>
                                      <Table data={m.data} />
                                  </div>
                              ) : <p className="text-sm leading-relaxed">{m.text}</p>}
                          </div>
                      </div>
                  ))}
                  {isTyping && <div className="text-xs text-slate-400 italic px-4 animate-pulse">Typing...</div>}
                  <div ref={scrollRef} />
              </div>

              <div className="p-4 bg-white border-t border-slate-200 flex gap-2">
                  <input 
                      className="flex-1 p-3 bg-slate-100 border-0 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none text-sm" 
                      value={input} 
                      onChange={e => setInput(e.target.value)} 
                      onKeyDown={e => e.key === 'Enter' && handleSend()} 
                      placeholder="Ask a question or type /chat..." 
                  />
                  <button className="bg-indigo-600 hover:bg-indigo-700 text-white px-6 rounded-xl font-bold transition-all text-sm" onClick={handleSend}>
                      Send
                  </button>
              </div>
          </div>
      </div>
    );

};

const Table = ({ data }) => {
    if (!data || !Array.isArray(data) || data.length === 0) return null;
    
    const columns = Object.keys(data[0]);

    return (
        <div className="mt-2 border border-slate-300 rounded-lg overflow-hidden bg-white shadow-sm">
            <div className="overflow-x-auto max-w-full">
                <table className="min-w-full divide-y divide-slate-200 text-xs">
                    <thead className="bg-indigo-600 text-white">
                        <tr>
                            {columns.map(col => (
                                <th key={col} className="px-3 py-2 text-left font-bold uppercase border-r border-indigo-500 last:border-0">
                                    {col}
                                </th>
                            ))}
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                        {data.map((row, i) => (
                            <tr key={i} className={i % 2 === 0 ? 'bg-white' : 'bg-slate-50'}>
                                {columns.map(col => (
                                    <td key={col} className="px-3 py-2 text-slate-700 border-r border-slate-100 last:border-0">
                                        {String(row[col])}
                                    </td>
                                ))}
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
};

export default App;
