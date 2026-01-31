import React, { useRef } from 'react';
import { motion, useScroll, useTransform, useSpring } from 'framer-motion';
import { User, Cpu, CheckCircle, GitMerge, Search, MessageSquare } from 'lucide-react';

const steps = [
    {
        id: 1,
        title: "Vatandaş Talebi",
        desc: "Vatandaş, herhangi bir kurulum gerekmeden doğrudan WhatsApp üzerinden talebini iletir.",
        icon: <MessageSquare className="w-8 h-8" />,
        color: "sky"
    },
    {
        id: 2,
        title: "Derinlemesine Analiz",
        desc: "LLM teknolojisi talebi anlar, duygusunu analiz eder ve anahtar kelimeleri çıkarır.",
        icon: <Search className="w-8 h-8" />,
        color: "indigo"
    },
    {
        id: 3,
        title: "Akıllı Karar Mekanizması",
        desc: "Bilinen konulara anında yanıt döner, karmaşık talepleri doğru departmana atar.",
        icon: <GitMerge className="w-8 h-8" />,
        color: "purple"
    },
    {
        id: 4,
        title: "Kesin Çözüm",
        desc: "Süreç tamamlandığında vatandaş bilgilendirilir ve memnuniyet anketi iletilir.",
        icon: <CheckCircle className="w-8 h-8" />,
        color: "emerald"
    }
];

const Workflow = () => {
    const containerRef = useRef(null);
    const { scrollYProgress } = useScroll({
        target: containerRef,
        offset: ["start center", "end center"]
    });

    const scaleY = useSpring(scrollYProgress, {
        stiffness: 100,
        damping: 30,
        restDelta: 0.001
    });

    return (
        <section id="process" ref={containerRef} className="py-40 relative overflow-hidden bg-grid">
            <div className="container mx-auto px-6">
                <div className="text-center mb-32">
                    <motion.h2
                        initial={{ opacity: 0, scale: 0.9 }}
                        whileInView={{ opacity: 1, scale: 1 }}
                        className="text-4xl md:text-6xl font-bold mb-6 tracking-tight"
                    >
                        Teknoloji <br />
                        <span className="premium-gradient">Nasıl Çalışır?</span>
                    </motion.h2>
                </div>

                <div className="relative max-w-4xl mx-auto">
                    {/* Progress Line */}
                    <div className="absolute left-[20px] md:left-1/2 top-0 bottom-0 w-[2px] bg-white/5 md:-translate-x-1/2">
                        <motion.div
                            style={{ scaleY, originY: 0 }}
                            className="absolute inset-0 bg-gradient-to-b from-sky-500 via-indigo-500 to-emerald-500 origin-top"
                        />
                    </div>

                    <div className="space-y-40">
                        {steps.map((step, index) => (
                            <motion.div
                                key={step.id}
                                initial={{ opacity: 0, x: index % 2 === 0 ? -50 : 50 }}
                                whileInView={{ opacity: 1, x: 0 }}
                                viewport={{ margin: "-100px" }}
                                className={`relative flex items-center gap-12 ${index % 2 === 0 ? "md:flex-row" : "md:flex-row-reverse"
                                    } flex-col md:flex-row`}
                            >
                                {/* Icon Hub */}
                                <div className="absolute left-[0px] md:left-1/2 w-10 h-10 md:w-16 md:h-16 rounded-full bg-slate-950 border-2 border-slate-800 md:-translate-x-1/2 z-20 flex items-center justify-center shadow-[0_0_20px_rgba(255,255,255,0.05)]">
                                    <div className="text-sky-400 scale-75 md:scale-100">{step.icon}</div>
                                </div>

                                <div className={`w-full md:w-1/2 ${index % 2 === 0 ? "md:text-right" : "md:text-left"} pl-16 md:pl-0`}>
                                    <div className="glass-morphism p-8 rounded-[2rem] border-white/5 hover:border-white/10 transition-colors group">
                                        <span className="text-sky-500 font-bold mb-4 block uppercase tracking-[0.3em] text-xs">Adım {step.id}</span>
                                        <h3 className="text-2xl font-bold mb-4 text-white group-hover:text-sky-400 transition-colors">{step.title}</h3>
                                        <p className="text-slate-400 leading-relaxed text-lg">
                                            {step.desc}
                                        </p>
                                    </div>
                                </div>

                                <div className="hidden md:block w-1/2" />
                            </motion.div>
                        ))}
                    </div>
                </div>
            </div>
        </section>
    );
};

export default Workflow;
