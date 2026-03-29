import { motion, AnimatePresence } from 'framer-motion';
import { useNovaStore } from '@store/novaStore';

/**
 * NovaOrb — The central animated sphere with state-based animations.
 * States: idle (breathing glow), listening (fast pulse), thinking (rotating arcs), speaking (ripple)
 */
export default function NovaOrb() {
    const novaState = useNovaStore((s) => s.novaState);

    const orbVariants = {
        idle: {
            scale: [1, 1.02, 1],
            boxShadow: [
                '0 0 60px rgba(6,182,212,0.2), 0 0 120px rgba(6,182,212,0.08), inset 0 0 40px rgba(6,182,212,0.1)',
                '0 0 80px rgba(6,182,212,0.35), 0 0 160px rgba(6,182,212,0.12), inset 0 0 50px rgba(6,182,212,0.2)',
                '0 0 60px rgba(6,182,212,0.2), 0 0 120px rgba(6,182,212,0.08), inset 0 0 40px rgba(6,182,212,0.1)',
            ],
            transition: { duration: 4, repeat: Infinity, ease: 'easeInOut' },
        },
        listening: {
            scale: [1, 1.08, 1],
            boxShadow: [
                '0 0 40px rgba(6,182,212,0.4), 0 0 80px rgba(6,182,212,0.2)',
                '0 0 70px rgba(6,182,212,0.7), 0 0 140px rgba(6,182,212,0.3)',
                '0 0 40px rgba(6,182,212,0.4), 0 0 80px rgba(6,182,212,0.2)',
            ],
            transition: { duration: 1, repeat: Infinity, ease: 'easeInOut' },
        },
        thinking: {
            scale: [1, 1.03, 1],
            boxShadow: [
                '0 0 50px rgba(245,158,11,0.3), 0 0 100px rgba(139,92,246,0.15)',
                '0 0 70px rgba(245,158,11,0.5), 0 0 130px rgba(139,92,246,0.25)',
                '0 0 50px rgba(245,158,11,0.3), 0 0 100px rgba(139,92,246,0.15)',
            ],
            transition: { duration: 2, repeat: Infinity, ease: 'easeInOut' },
        },
        speaking: {
            scale: [1, 1.04, 1, 1.02, 1],
            boxShadow: [
                '0 0 50px rgba(16,185,129,0.3), 0 0 100px rgba(16,185,129,0.1)',
                '0 0 70px rgba(16,185,129,0.5), 0 0 140px rgba(16,185,129,0.2)',
                '0 0 50px rgba(16,185,129,0.3), 0 0 100px rgba(16,185,129,0.1)',
                '0 0 60px rgba(16,185,129,0.4), 0 0 120px rgba(16,185,129,0.15)',
                '0 0 50px rgba(16,185,129,0.3), 0 0 100px rgba(16,185,129,0.1)',
            ],
            transition: { duration: 1.5, repeat: Infinity, ease: 'easeInOut' },
        },
    };

    const ring1Variants = {
        idle: { rotate: 360, transition: { duration: 30, repeat: Infinity, ease: 'linear' } },
        listening: { rotate: 360, scale: [1, 1.05, 1], transition: { rotate: { duration: 8, repeat: Infinity, ease: 'linear' }, scale: { duration: 0.8, repeat: Infinity, ease: 'easeInOut' } } },
        thinking: { rotate: 360, transition: { duration: 4, repeat: Infinity, ease: 'linear' } },
        speaking: { rotate: 360, transition: { duration: 12, repeat: Infinity, ease: 'linear' } },
    };

    const ring2Variants = {
        idle: { rotate: -360, transition: { duration: 45, repeat: Infinity, ease: 'linear' } },
        listening: { rotate: -360, transition: { duration: 12, repeat: Infinity, ease: 'linear' } },
        thinking: { rotate: -360, transition: { duration: 3, repeat: Infinity, ease: 'linear' } },
        speaking: { rotate: -360, scale: [1, 1.03, 1], transition: { rotate: { duration: 15, repeat: Infinity, ease: 'linear' }, scale: { duration: 1.2, repeat: Infinity, ease: 'easeInOut' } } },
    };

    const ring3Variants = {
        idle: { rotate: 360, opacity: 0.2, transition: { rotate: { duration: 60, repeat: Infinity, ease: 'linear' }, opacity: { duration: 3, repeat: Infinity, ease: 'easeInOut', repeatType: 'reverse' } } },
        listening: { rotate: 360, opacity: [0.2, 0.5, 0.2], transition: { rotate: { duration: 15, repeat: Infinity, ease: 'linear' }, opacity: { duration: 1, repeat: Infinity, ease: 'easeInOut' } } },
        thinking: { rotate: 360, opacity: [0.3, 0.6, 0.3], transition: { rotate: { duration: 5, repeat: Infinity, ease: 'linear' }, opacity: { duration: 1.5, repeat: Infinity, ease: 'easeInOut' } } },
        speaking: { rotate: 360, opacity: 0.3, transition: { rotate: { duration: 20, repeat: Infinity, ease: 'linear' } } },
    };

    const stateGradient = {
        idle: 'radial-gradient(circle at 35% 35%, rgba(6,182,212,0.4), rgba(139,92,246,0.2) 50%, rgba(3,7,18,0.9) 100%)',
        listening: 'radial-gradient(circle at 35% 35%, rgba(6,182,212,0.6), rgba(6,182,212,0.3) 50%, rgba(3,7,18,0.85) 100%)',
        thinking: 'radial-gradient(circle at 35% 35%, rgba(245,158,11,0.5), rgba(139,92,246,0.3) 50%, rgba(3,7,18,0.85) 100%)',
        speaking: 'radial-gradient(circle at 35% 35%, rgba(16,185,129,0.5), rgba(6,182,212,0.2) 50%, rgba(3,7,18,0.85) 100%)',
    };

    const stateLabel = {
        idle: 'Ready',
        listening: 'Listening',
        thinking: 'Processing',
        speaking: 'Speaking',
    };

    return (
        <div className="orb-container">
            {/* Outer dashed ring */}
            <motion.div
                className="orb-ring orb-ring--3"
                variants={ring3Variants}
                animate={novaState}
            />

            {/* Middle ring */}
            <motion.div
                className="orb-ring orb-ring--2"
                variants={ring2Variants}
                animate={novaState}
            />

            {/* Inner ring */}
            <motion.div
                className="orb-ring orb-ring--1"
                variants={ring1Variants}
                animate={novaState}
            />

            {/* Core orb */}
            <motion.div
                className="orb-core"
                variants={orbVariants}
                animate={novaState}
                style={{ background: stateGradient[novaState] }}
            />

            {/* Status label */}
            <motion.div
                className={`orb-status orb-status--${novaState}`}
                key={novaState}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
            >
                {stateLabel[novaState]}
            </motion.div>
        </div>
    );
}
