import { motion, AnimatePresence } from 'framer-motion';
import { useNovaStore } from '@store/novaStore';
import { User, Settings2, RefreshCw, MessageSquare, Database } from 'lucide-react';

/**
 * MemoryPanel — Left sidebar showing NOVA's persistent memory
 * with neon-cyan glassmorphic cards and stagger animations.
 */

const categoryIcons = {
    contact: User,
    preference: Settings2,
    habit: RefreshCw,
    interaction: MessageSquare,
    general: Database,
};

const categoryColors = {
    contact: '#06b6d4',
    preference: '#8b5cf6',
    habit: '#10b981',
    interaction: '#f59e0b',
    general: '#64748b',
};

export default function MemoryPanel() {
    const memories = useNovaStore((s) => s.memories);

    return (
        <div className="glass-panel memory-panel" id="memory-panel">
            <div className="panel-header">
                <h2 className="panel-header__title">Memory</h2>
                <span className="panel-header__badge">{memories.length} items</span>
            </div>
            <div className="memory-panel__list">
                <AnimatePresence>
                    {memories.map((mem, i) => {
                        const Icon = categoryIcons[mem.type] || Database;
                        const color = categoryColors[mem.type] || '#64748b';

                        return (
                            <motion.div
                                key={mem.id}
                                className="memory-card"
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                exit={{ opacity: 0, x: -20 }}
                                transition={{ delay: i * 0.05, duration: 0.3 }}
                                whileHover={{ x: 4 }}
                            >
                                <div
                                    className={`memory-card__icon memory-card__icon--${mem.type}`}
                                    style={{ color }}
                                >
                                    <Icon size={14} />
                                </div>
                                <div className="memory-card__body">
                                    <p className="memory-card__label">{mem.label}</p>
                                    <p className="memory-card__detail">{mem.detail}</p>
                                </div>
                                <span className="memory-card__time">{mem.time}</span>
                            </motion.div>
                        );
                    })}
                </AnimatePresence>
            </div>
        </div>
    );
}
