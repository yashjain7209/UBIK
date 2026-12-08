// Mounts the Agentation feedback toolbar on the page. Built into assets/vendor/agentation.js by `npm run build:agentation`.
import React from 'react';
import { createRoot } from 'react-dom/client';
import { Agentation } from 'agentation';

const host = document.createElement('div');
host.id = 'agentation-root';
document.body.appendChild(host);
createRoot(host).render(React.createElement(Agentation));
