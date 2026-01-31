import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bot, User, CheckCircle, Send, Cpu, Layers } from 'lucide-react';

const FeatureShowcase = () => {
    const [messages, setMessages] = useState([]);
    const [isTyping, setIsTyping] = useState(false);
    const [step, setStep] = useState(0);

    const demoScript = [
        { type: 'user', text: 'Selam, sokaktaki aydınlatma direği çalışmıyor, ne yapmalıyım?' },
        { type: 'ai', text: 'Merhaba! Gördüğüm kadarıyla bir sokak aydınlatma sorunu bildiriyorsunuz. Konumunuzu paylaşabilir misiniz?', classify: 'Fen İşleri - Aydınlatma' },
        { type: 'user', text: 'Atatürk Caddesi No:45 önü.' },
        { type: 'ai', text: 'Teşekkürler. Talebiniz alındı ve Fen İşleri ekiplerine iletildi. Talep No: #8921. 24 saat içinde müdahale edilecektir.', success: true }
    ];

    useEffect(() => {
        if (step < demoScript.length) {
            const timeout = setTimeout(() => {
                setIsTyping(true);
                const typeDelay = setTimeout(() => {
                    setMessages(prev => [...prev, demoScript[step]]);
                    setIsTyping(false);
                    setStep(s => s + 1);
                }, 800); // Hızlandırıldı: 1500ms -> 800ms
                return () => clearTimeout(typeDelay);
            }, 1000); // Hızlandırıldı: 2000ms -> 1000ms
            return () => clearTimeout(timeout);
        } else {
            setTimeout(() => {
                setMessages([]);
                setStep(0);
            }, 3000); // Hızlandırıldı: 5000ms -> 3000ms
        }
    }, [step]);

    return (
        <section className="py-32 relative overflow-hidden bg-slate-950/50">
            <div className="container mx-auto px-6">
                <div className="grid lg:grid-cols-2 gap-20 items-center">

                    <div>
                        <motion.h2
                            initial={{ opacity: 0, x: -20 }}
                            whileInView={{ opacity: 1, x: 0 }}
                            className="text-4xl md:text-5xl font-bold mb-8 tracking-tight"
                        >
                            Yapay Zeka <br />
                            <span className="premium-gradient">İş Başında</span>
                        </motion.h2>
                        <p className="text-slate-400 text-lg mb-12 leading-relaxed">
                            Vatandaş taleplerini sadece okumaz, anlar. <br />
                            Konu sınıflandırma, departman yönlendirme ve anlık yanıt verme süreçlerini milisaniyeler içinde tamamlar.
                        </p>

                        <div className="space-y-6">
                            {[
                                { icon: <Cpu />, title: "Anlamlandırma", desc: "Doğal dil işleme ile talep içeriğini analiz eder." },
                                { icon: <Layers />, title: "Otomatik Sınıflandırma", desc: "Talebi ilgili belediye departmanına eşleştirir." },
                                { icon: <CheckCircle />, title: "Sürekli İletişim", desc: "Çözüm sürecinde vatandaşı anlık bilgilendirir." }
                            ].map((item, i) => (
                                <div key={i} className="flex gap-4">
                                    <div className="w-12 h-12 rounded-xl bg-sky-500/10 flex items-center justify-center shrink-0 text-sky-400 border border-sky-500/20">
                                        {item.icon}
                                    </div>
                                    <div>
                                        <h4 className="font-bold text-white text-lg">{item.title}</h4>
                                        <p className="text-slate-500 text-sm">{item.desc}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>

                    <div className="relative">
                        {/* Phone Frame Mockup */}
                        <div className="relative mx-auto w-full max-w-[400px] h-[700px] glass rounded-[3rem] border-4 border-white/10 shadow-2xl p-4 overflow-hidden">
                            {/* Chat Header */}
                            <div className="p-6 border-b border-white/5 flex items-center gap-3 bg-white/[0.02]">
                                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-sky-500 to-indigo-500 flex items-center justify-center">
                                    <Bot className="text-white w-6 h-6" />
                                </div>
                                <div>
                                    <h4 className="font-bold text-white text-sm">Belediye Asistanı</h4>
                                    <div className="flex items-center gap-1.5">
                                        <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                                        <span className="text-[10px] text-emerald-500 font-bold uppercase tracking-widest">Çevrimiçi</span>
                                    </div>
                                </div>
                            </div>

                            {/* Chat Area */}
                            <div className="h-[550px] overflow-y-auto p-4 space-y-4 no-scrollbar">
                                <AnimatePresence>
                                    {messages.map((m, i) => (
                                        <motion.div
                                            key={i}
                                            initial={{ opacity: 0, y: 10, scale: 0.95 }}
                                            animate={{ opacity: 1, y: 0, scale: 1 }}
                                            className={`flex ${m.type === 'user' ? 'justify-end' : 'justify-start'}`}
                                        >
                                            <div className={`max-w-[80%] rounded-2xl p-4 text-sm ${m.type === 'user'
                                                ? 'bg-sky-600 text-white rounded-tr-none'
                                                : 'bg-white/5 text-slate-200 border border-white/10 rounded-tl-none'
                                                }`}>
                                                {m.text}
                                                {m.classify && (
                                                    <div className="mt-2 pt-2 border-t border-white/10 flex items-center gap-2 text-[10px] font-bold text-sky-400 uppercase tracking-widest">
                                                        <Cpu size={12} /> {m.classify}
                                                    </div>
                                                )}
                                            </div>
                                        </motion.div>
                                    ))}
                                    {isTyping && (
                                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex gap-2 p-2">
                                            <div className="flex gap-1 animate-pulse">
                                                <div className="w-1.5 h-1.5 bg-sky-500 rounded-full" />
                                                <div className="w-1.5 h-1.5 bg-sky-500 rounded-full delay-75" />
                                                <div className="w-1.5 h-1.5 bg-sky-500 rounded-full delay-150" />
                                            </div>
                                        </motion.div>
                                    )}
                                </AnimatePresence>
                            </div>

                            {/* Input Mockup */}
                            <div className="absolute bottom-6 left-4 right-4 h-12 glass rounded-full flex items-center px-4 justify-between border-white/20">
                                <span className="text-slate-500 text-xs">Mesajınızı yazın...</span>
                                <div className="w-8 h-8 rounded-full bg-sky-500 flex items-center justify-center">
                                    <Send className="text-white w-4 h-4" />
                                </div>
                            </div>
                        </div>

                        {/* Background Glow */}
                        <div className="absolute -z-10 top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[120%] h-[120%] bg-sky-500/10 rounded-full blur-[100px]" />
                    </div>

                </div>
            </div>
        </section>
    );
};

export default FeatureShowcase;
