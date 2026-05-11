import { motion, AnimatePresence } from 'motion/react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  Cell, AreaChart, Area 
} from 'recharts';
import { 
  Files, FileCheck, Receipt, FileText, CreditCard, ClipboardList, 
  Search, TrendingUp, Cpu, Mail, Sparkles, Zap, Brain
} from 'lucide-react';
import { cn } from '@/src/lib/utils';
import { useState, useEffect, useRef } from 'react';

const initialCategories = [
  { name: 'Receipts', icon: Receipt, value: 3240, color: '#38bdf8' },
  { name: 'Forms', icon: ClipboardList, value: 4120, color: '#8b5cf6' },
  { name: 'Bills', icon: CreditCard, value: 2850, color: '#6366f1' },
  { name: 'Invoices', icon: FileText, value: 2272, color: '#ec4899' },
];

const timeData = [
  { time: '00:00', processed: 400 },
  { time: '04:00', processed: 300 },
  { time: '08:00', processed: 900 },
  { time: '12:00', processed: 1500 },
  { time: '16:00', processed: 1200 },
  { time: '20:00', processed: 800 },
  { time: '23:59', processed: 600 },
];

interface IncomingDoc {
  id: string;
  name: string;
  type: string;
  status: 'PENDING' | 'CLASSIFYING' | 'DONE';
  timestamp: Date;
  category?: string;
}

function StatCard({ title, value, icon: Icon, color, trend }: { 
  title: string, value: string | number, icon: any, color: string, trend?: string 
}) {
  return (
    <motion.div 
      whileHover={{ y: -5, scale: 1.02 }}
      className="glass-panel p-6 rounded-2xl relative overflow-hidden group border-white/5 active:scale-95 transition-all"
    >
      <div className={cn("absolute -top-10 -right-10 p-4 opacity-[0.03] group-hover:opacity-10 transition-opacity rotate-12", color)}>
        <Icon size={160} />
      </div>
      <div className="relative z-10 space-y-2">
        <div className="flex items-center space-x-2 text-slate-400 text-sm">
          <div className={cn("p-1.5 rounded-lg bg-white/5", color)}>
            <Icon className="w-4 h-4" />
          </div>
          <span className="font-medium tracking-wide">{title}</span>
        </div>
        <div className="flex items-end space-x-3">
          <span className="text-3xl font-bold tracking-tight">{value.toLocaleString()}</span>
          {trend && (
            <span className="text-emerald-400 text-xs flex items-center mb-1 font-mono">
              <TrendingUp className="w-3 h-3 mr-1" />
              {trend}
            </span>
          )}
        </div>
      </div>
    </motion.div>
  );
}

export function Dashboard() {
  const [categories, setCategories] = useState(initialCategories);
  const [incomingDocs, setIncomingDocs] = useState<IncomingDoc[]>([]);
  const [totalProcessed, setTotalProcessed] = useState(12482);
  const feedRef = useRef<HTMLDivElement>(null);

  // Simulate incoming documents
  useEffect(() => {
    const interval = setInterval(() => {
      const types = ['email', 'document', 'scan'];
      const randomType = types[Math.floor(Math.random() * types.length)];
      const names = ['Inbound_Query', 'Invoice_Draft', 'Service_Receipt', 'Form_Submission'];
      const randomName = `${names[Math.floor(Math.random() * names.length)]}_${Math.floor(Math.random() * 1000)}`;

      const newDoc: IncomingDoc = {
        id: Math.random().toString(36).substr(2, 9),
        name: randomName,
        type: randomType,
        status: 'PENDING',
        timestamp: new Date(),
      };

      setIncomingDocs(prev => [newDoc, ...prev].slice(0, 50));
    }, 4000);

    return () => clearInterval(interval);
  }, []);

  const classifyDoc = (id: string) => {
    setIncomingDocs(prev => prev.map(doc => {
      if (doc.id === id && doc.status === 'PENDING') {
        // Start classifying
        return { ...doc, status: 'CLASSIFYING' as const };
      }
      return doc;
    }));

    // Finish classifying after a delay
    setTimeout(() => {
      const catIndex = Math.floor(Math.random() * categories.length);
      const chosenCat = categories[catIndex].name;

      setIncomingDocs(prev => prev.map(doc => {
        if (doc.id === id) {
          return { ...doc, status: 'DONE' as const, category: chosenCat };
        }
        return doc;
      }));

      // Update global stats
      setCategories(prev => prev.map((cat, i) => 
        i === catIndex ? { ...cat, value: cat.value + 1 } : cat
      ));
      setTotalProcessed(prev => prev + 1);
    }, 1500);
  };

  const classifyAll = () => {
    incomingDocs.filter(d => d.status === 'PENDING').forEach(d => classifyDoc(d.id));
  };

  return (
    <section id="demo" className="px-4 relative">
      <div className="container mx-auto">
        <div className="flex flex-col md:flex-row justify-between items-end mb-12 gap-8">
          <div className="space-y-4">
            <h2 className="text-4xl md:text-5xl font-bold text-gradient flex items-center gap-4">
               Neural Command Center
               <div className="flex items-center space-x-1 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-[10px] font-mono text-emerald-400 shadow-[0_0_15px_rgba(16,185,129,0.1)]">
                  <div className="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-pulse shadow-[0_0_8px_rgba(16,185,129,1)]" />
                  <span>SYSTEM ONLINE</span>
               </div>
            </h2>
            <p className="text-slate-400 max-w-xl font-light">
              Real-time document ingress and autonomous neural classification engine.
            </p>
          </div>
          <div className="flex items-center space-x-4">
             <button 
                onClick={classifyAll}
                className="magnetic-button bg-sky-500 hover:bg-sky-400 text-slate-950 flex items-center space-x-2 text-sm font-bold shadow-[0_0_25px_rgba(56,189,248,0.4)] group overflow-hidden relative"
             >
                <div className="absolute inset-0 bg-white/20 translate-x-[-100%] group-hover:translate-x-[100%] transition-transform duration-500 skew-x-12" />
                <Brain className="w-4 h-4" />
                <span>Auto-Classify All</span>
             </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          <div className="lg:col-span-1 space-y-6">
            <StatCard 
              title="Global Throughput" 
              value={totalProcessed} 
              icon={Files} 
              color="text-sky-400" 
              trend="+2.4k/hr" 
            />
            
            <div className="glass-panel rounded-2xl flex flex-col h-[524px] overflow-hidden border border-white/5 relative bg-slate-950/40">
              <div className="absolute top-0 left-0 w-full h-[2px] bg-gradient-to-r from-transparent via-sky-500 to-transparent animate-scan" />
              <div className="p-4 border-b border-white/5 flex items-center justify-between bg-white/5 backdrop-blur-md">
                <h3 className="text-xs font-mono uppercase tracking-widest text-slate-400 flex items-center">
                  <Zap className="w-4 h-4 mr-2 text-amber-400 animate-pulse" />
                  Live Ingress
                </h3>
                <span className="text-[10px] font-mono text-slate-500 bg-white/5 px-2 py-0.5 rounded border border-white/5">{incomingDocs.length} active</span>
              </div>
              
              <div className="flex-1 overflow-y-auto p-4 space-y-3 custom-scrollbar" ref={feedRef}>
                <AnimatePresence initial={false}>
                  {incomingDocs.map((doc) => (
                    <motion.div 
                      key={doc.id}
                      initial={{ opacity: 0, y: 10, scale: 0.95 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      exit={{ opacity: 0, scale: 0.9, x: 20 }}
                      className={cn(
                        "p-3 border rounded-xl flex items-center justify-between group transition-all duration-300",
                        doc.status === 'DONE' ? 'bg-emerald-500/5 border-emerald-500/20' : 'bg-white/5 border-white/5'
                      )}
                    >
                      <div className="flex items-center space-x-3 overflow-hidden">
                        <div className={cn(
                          "w-9 h-9 rounded-lg flex items-center justify-center shrink-0 transition-shadow duration-500",
                          doc.status === 'DONE' ? 'bg-emerald-500/20 text-emerald-400 shadow-[0_0_10px_rgba(16,185,129,0.2)]' : 'bg-white/5 text-slate-500'
                        )}>
                          {doc.type === 'email' ? <Mail size={18} /> : <FileText size={18} />}
                        </div>
                        <div className="truncate">
                           <p className="text-[11px] font-bold truncate group-hover:text-white transition-colors">{doc.name}</p>
                           <p className={cn(
                             "text-[9px] font-mono uppercase tracking-tighter",
                             doc.status === 'DONE' ? 'text-emerald-400/70' : 'text-slate-500'
                           )}>
                             {doc.status === 'DONE' ? `✓ ${doc.category}` : doc.status}
                           </p>
                        </div>
                      </div>
                      
                      <div className="flex items-center">
                        {doc.status === 'PENDING' && (
                          <button 
                            onClick={() => classifyDoc(doc.id)}
                            className="p-1.5 hover:bg-sky-500 hover:text-slate-950 text-sky-500 rounded-lg transition-all border border-sky-500/20 hover:scale-110 active:scale-90"
                          >
                            <Sparkles size={14} />
                          </button>
                        )}

                        {doc.status === 'CLASSIFYING' && (
                           <div className="w-5 h-5 border-2 border-sky-500/20 border-t-sky-500 rounded-full animate-spin shadow-[0_0_8px_rgba(56,189,248,0.3)]" />
                        )}
                        
                        {doc.status === 'DONE' && (
                           <motion.div 
                             initial={{ scale: 0 }}
                             animate={{ scale: 1 }}
                             className="w-5 h-5 flex items-center justify-center text-emerald-400"
                           >
                              <FileCheck size={16} />
                           </motion.div>
                        )}
                      </div>
                    </motion.div>
                  ))}
                </AnimatePresence>
                {incomingDocs.length === 0 && (
                   <div className="h-full flex flex-col items-center justify-center text-slate-600 space-y-2 opacity-50">
                      <div className="w-12 h-12 border-2 border-dashed border-slate-700 rounded-full flex items-center justify-center">
                         <Files size={24} />
                      </div>
                      <p className="text-xs font-mono uppercase">Listening for packets...</p>
                   </div>
                )}
              </div>
            </div>
          </div>

          {/* Charts Area */}
          <div className="lg:col-span-3 grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Distribution Chart */}
            <div className="glass-panel p-8 rounded-3xl min-h-[400px] flex flex-col relative group overflow-hidden">
              <div className="absolute top-0 left-0 w-full h-[1px] bg-gradient-to-r from-transparent via-sky-500/50 to-transparent" />
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h3 className="text-xl font-bold tracking-tight">Distribution Matrix</h3>
                  <p className="text-slate-500 text-xs font-mono uppercase tracking-widest mt-1">Classification Core</p>
                </div>
                <div className="p-3 bg-sky-500/10 rounded-2xl border border-sky-500/20">
                  <ClipboardList className="w-6 h-6 text-sky-400" />
                </div>
              </div>
              
              <div className="flex-1 w-full min-h-[250px]">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={categories}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} opacity={0.5} />
                    <XAxis 
                      dataKey="name" 
                      axisLine={false} 
                      tickLine={false} 
                      tick={{ fill: '#475569', fontSize: 10, fontWeight: 600 }}
                      dy={10}
                    />
                    <YAxis hide />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: '#020617', 
                        border: '1px solid rgba(56,189,248,0.2)',
                        borderRadius: '16px',
                        boxShadow: '0 20px 50px rgba(0,0,0,0.8)'
                      }}
                      itemStyle={{ color: '#fff' }}
                      cursor={{ fill: 'rgba(255,255,255,0.03)' }}
                    />
                    <Bar dataKey="value" radius={[8, 8, 0, 0]} animationDuration={1500} animationEasing="ease-out">
                      {categories.map((entry, index) => (
                        <Cell 
                          key={`cell-${index}`} 
                          fill={entry.color} 
                          fillOpacity={0.7}
                          className="hover:fill-opacity-100 transition-all duration-300"
                          style={{ filter: `drop-shadow(0 0 10px ${entry.color}44)` }}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-8 pt-8 border-t border-white/5">
                {categories.map((item) => (
                  <div key={item.name} className="space-y-1 group/item cursor-pointer">
                    <div className="flex items-center space-x-2">
                       <div className="w-2.5 h-2.5 rounded-full shadow-[0_0_8px_rgba(255,255,255,0.1)] transition-shadow group-hover/item:shadow-[0_0_12px_rgba(255,255,255,0.3)]" style={{ backgroundColor: item.color }} />
                       <span className="text-[11px] font-bold text-slate-500 group-hover/item:text-slate-300 transition-colors uppercase tracking-wider">{item.name}</span>
                    </div>
                    <motion.p 
                      key={item.value}
                      initial={{ y: 5, opacity: 0 }}
                      animate={{ y: 0, opacity: 1 }}
                      className="font-mono font-bold text-xl text-white pl-4"
                    >
                       {item.value.toLocaleString()}
                    </motion.p>
                  </div>
                ))}
              </div>
            </div>

            {/* Performance/Time Chart */}
            <div className="glass-panel p-8 rounded-3xl min-h-[400px] flex flex-col relative overflow-hidden">
               <div className="absolute top-0 right-0 w-32 h-32 bg-purple-500/5 blur-[100px] rounded-full" />
               <div className="flex items-center justify-between mb-8">
                <div>
                  <h3 className="text-xl font-bold tracking-tight">Neural Velocity</h3>
                  <p className="text-slate-500 text-xs font-mono uppercase tracking-widest mt-1">24H Signal Strength</p>
                </div>
                <div className="p-3 bg-purple-500/10 rounded-2xl border border-purple-500/20">
                  <Cpu className="w-6 h-6 text-purple-400" />
                </div>
              </div>

              <div className="flex-1 w-full min-h-[250px]">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={timeData}>
                    <defs>
                      <linearGradient id="colorProc" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#c084fc" stopOpacity={0.4}/>
                        <stop offset="95%" stopColor="#c084fc" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} opacity={0.3} />
                    <XAxis 
                      dataKey="time" 
                      axisLine={false} 
                      tickLine={false} 
                      tick={{ fill: '#475569', fontSize: 10 }}
                      dy={10}
                    />
                    <YAxis hide />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: '#020617', 
                        border: '1px solid rgba(192,132,252,0.2)',
                        borderRadius: '16px'
                      }}
                    />
                    <Area 
                      type="monotone" 
                      dataKey="processed" 
                      stroke="#c084fc" 
                      strokeWidth={4}
                      fillOpacity={1} 
                      fill="url(#colorProc)" 
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>

              <div className="mt-8 space-y-4">
                <div className="flex items-center justify-between p-4 rounded-xl bg-slate-900/50 border border-white/5 backdrop-blur-sm group hover:border-purple-500/30 transition-colors">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 rounded-xl bg-purple-500/10 flex items-center justify-center group-hover:bg-purple-500/20 transition-colors">
                       <Sparkles className="w-5 h-5 text-purple-400" />
                    </div>
                    <div>
                      <p className="text-[12px] font-bold text-white">Neural Engine v5.0</p>
                      <p className="text-[10px] text-slate-500 font-mono">LATENCY: 0.8ms</p>
                    </div>
                  </div>
                  <div className="flex -space-x-2">
                     {[1,2,3].map(i => (
                        <div key={i} className="w-7 h-7 rounded-full border-2 border-slate-950 bg-slate-800 flex items-center justify-center text-[9px] font-bold text-slate-400 group-hover:text-purple-400 transition-colors">
                           {i}
                        </div>
                     ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Categories Quick-View */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mt-6">
          {categories.map((item, i) => (
            <motion.div
              onClick={() => {
                const newDoc: IncomingDoc = {
                   id: Math.random().toString(36).substr(2, 9),
                   name: `Doc_${item.name.slice(0,3)}_${Math.floor(Math.random()*1000)}`,
                   type: 'manual',
                   status: 'DONE',
                   timestamp: new Date(),
                   category: item.name
                };
                setIncomingDocs(prev => [newDoc, ...prev].slice(0, 50));
                setCategories(prev => prev.map(c => c.name === item.name ? { ...c, value: c.value + 1 } : c));
                setTotalProcessed(prev => prev + 1);
              }}
              key={i}
              initial={{ opacity: 0, y: 15 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.1 }}
              className="glass-panel p-6 rounded-2xl flex items-center justify-between group cursor-pointer hover:border-white/20 transition-all border border-white/5 active:scale-95 bg-slate-950/20 hover:bg-slate-900/40"
            >
              <div className="flex items-center space-x-4">
                <div 
                  className={cn("p-4 rounded-xl bg-white/5 group-hover:bg-white/10 transition-all duration-300", item.color)}
                  style={{ filter: `drop-shadow(0 0 8px ${item.color}44)` }}
                >
                  <item.icon className="w-7 h-7 group-hover:scale-110 transition-transform" />
                </div>
                <div className="space-y-0.5">
                   <span className="text-[10px] font-mono tracking-widest text-slate-500 uppercase group-hover:text-slate-300 transition-colors">{item.name}</span>
                   <p className="font-mono font-bold text-2xl text-white">{item.value.toLocaleString()}</p>
                </div>
              </div>
              <div className="opacity-0 group-hover:opacity-100 transition-all -translate-x-2 group-hover:translate-x-0">
                 <Zap className={cn("w-5 h-5", item.color)} />
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
