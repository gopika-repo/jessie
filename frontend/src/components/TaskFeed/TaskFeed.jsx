import { motion, AnimatePresence } from 'framer-motion';
import { useNovaStore } from '@store/novaStore';
import { Check, Loader, Clock } from 'lucide-react';

/**
 * TaskFeedPanel — Right sidebar with timeline-style live execution log.
 * Shows task steps with status indicators (done/active/pending).
 */

const statusIcons = {
    done: Check,
    active: Loader,
    pending: Clock,
};

export default function TaskFeedPanel() {
    const tasks = useNovaStore((s) => s.tasks);

    return (
        <div className="glass-panel task-panel" id="task-feed-panel">
            <div className="panel-header">
                <h2 className="panel-header__title">Activity</h2>
                <span className="panel-header__badge">Live</span>
            </div>
            <div className="task-panel__list">
                <AnimatePresence>
                    {tasks.map((task, i) => {
                        const Icon = statusIcons[task.status] || Clock;
                        return (
                            <motion.div
                                key={task.id}
                                className="task-step"
                                initial={{ opacity: 0, y: -12 }}
                                animate={{ opacity: 1, y: 0 }}
                                exit={{ opacity: 0, y: -12 }}
                                transition={{ delay: i * 0.04, duration: 0.25 }}
                            >
                                <div className={`task-step__dot task-step__dot--${task.status}`}>
                                    <Icon size={10} />
                                </div>
                                <div className="task-step__body">
                                    <p className={`task-step__text ${task.status === 'active' ? 'task-step__text--active' : ''}`}>
                                        {task.text}
                                    </p>
                                    <div className="task-step__meta">
                                        <span className="task-step__time">{task.time}</span>
                                        {task.tag && (
                                            <span className="task-step__tag">{task.tag}</span>
                                        )}
                                    </div>
                                </div>
                            </motion.div>
                        );
                    })}
                </AnimatePresence>
            </div>
        </div>
    );
}
