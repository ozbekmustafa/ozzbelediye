import React from 'react';
import { motion, useScroll, useTransform } from 'framer-motion';
import { ArrowRight, Bot, ShieldCheck, Zap, Globe, Sparkles } from 'lucide-react';

const Hero = () => {
    const { scrollY } = useScroll();
    const y1 = useTransform(scrollY, [0, 500], [0, 200]);
    const opacity = useTransform(scrollY, [0, 300], [1, 0]);

    return (
        <section className="relative min-h-[110vh] flex items-center pt-20 overflow-hidden bg-grid">
            {/* Premium Background Effects */}
            <div className="noise-bg" />
            <div className="absolute top-[-10%] left-[-10%] w-[50%] h-[50%] bg-sky-500/20 rounded-full blur-[120px] animate-pulse" />
            <div className="absolute bottom-[-10%] right-[-10%] w-[50%] h-[50%] bg-indigo-500/20 rounded-full blur-[120px] animate-pulse delay-700" />

            <div className="container mx-auto px-6 relative z-10">
                <div className="flex flex-col items-center text-center">

                    {/* Badge */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.8 }}
                        animate={{ opacity: 1, scale: 1 }}
                        className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass border border-white/10 mb-8"
                    >
                        <Sparkles className="w-4 h-4 text-sky-400" />
                        <span className="text-sm font-medium tracking-wide text-sky-100/80">Türkiye'nin En Gelişmiş Belediye Yapay Zekası</span>
                    </motion.div>

                    {/* Main Headline */}
                    <motion.h1
                        initial={{ opacity: 0, y: 30 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, ease: "easeOut" }}
                        className="text-5xl sm:text-6xl md:text-8xl lg:text-9xl font-extrabold mb-8 tracking-tighter"
                    >
                        Hızlı İletişimin <br />
                        <span className="premium-gradient uppercase">Geleceği</span>
                    </motion.h1>

                    {/* Subtext */}
                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.2 }}
                        className="text-xl md:text-2xl text-slate-400 mb-12 max-w-3xl leading-relaxed"
                    >
                        Vatandaşlarınızla kurduğunuz iletişimi otonom hale getirin.
                        Yapay zeka ile talepleri saniyeler içinde anlayın, sınıflandırın ve çözün.
                    </motion.p>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.4 }}
                        className="flex justify-center mb-20"
                    >
                        <a href="#features" className="btn-wow text-lg group">
                            Hemen Deneyimleyin
                            <ArrowRight className="inline-block ml-2 w-5 h-5 group-hover:translate-x-1 transition-transform" />
                        </a>
                    </motion.div>

                    {/* Floating Hero Visual */}
                    <motion.div
                        style={{ y: y1, opacity }}
                        className="relative w-full max-w-5xl mt-12"
                    >
                        <div className="relative glass rounded-3xl p-4 border border-white/10 shadow-[0_0_100px_rgba(14,165,233,0.2)]">
                            <div className="absolute inset-0 bg-gradient-to-t from-[#020617] via-transparent to-transparent z-10" />
                            <img
                                src="https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&q=80&w=2670"
                                alt="AI Intelligence"
                                className="rounded-2xl w-full h-[500px] object-cover opacity-60"
                            />

                            {/* Floating Orbitals */}
                            <motion.div
                                animate={{ rotate: 360 }}
                                transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
                                className="absolute inset-0 z-20 pointer-events-none"
                            >
                                <div className="absolute top-1/4 left-10 w-20 h-20 glass rounded-2xl flex items-center justify-center -rotate-12">
                                    <Bot className="text-sky-400 w-10 h-10" />
                                </div>
                                <div className="absolute bottom-1/4 right-10 w-24 h-24 glass rounded-3xl flex items-center justify-center rotate-12">
                                    <ShieldCheck className="text-indigo-400 w-12 h-12" />
                                </div>
                            </motion.div>
                        </div>

                        {/* Realtime Stats Overlay */}
                        <div className="absolute -bottom-10 left-1/2 -translate-x-1/2 grid grid-cols-3 gap-4 w-[90%] md:w-auto z-30">
                            {[
                                { label: "AI Karar Hızı", val: "20ms", icon: <Zap /> },
                                { label: "Vatandaş Memnuniyeti", val: "%98", icon: <Sparkles /> },
                                { label: "Aktif Belediye", val: "12+", icon: <Globe /> }
                            ].map((stat, i) => (
                                <div key={i} className="glass border-white/10 px-8 py-6 rounded-2xl flex flex-col items-center">
                                    <div className="text-sky-400 mb-2">{stat.icon}</div>
                                    <div className="text-2xl font-bold text-white">{stat.val}</div>
                                    <div className="text-xs text-slate-500 uppercase tracking-widest">{stat.label}</div>
                                </div>
                            ))}
                        </div>
                    </motion.div>
                </div>
            </div>
        </section>
    );
};

export default Hero;
