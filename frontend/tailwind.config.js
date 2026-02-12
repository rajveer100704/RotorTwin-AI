/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        './app/**/*.{js,ts,jsx,tsx}',
        './components/**/*.{js,ts,jsx,tsx}',
    ],
    darkMode: 'class',
    theme: {
        extend: {
            colors: {
                brand: {
                    50: '#eef7ff',
                    100: '#d9ecff',
                    200: '#bcdfff',
                    300: '#8ecbff',
                    400: '#58adff',
                    500: '#3b8bff',
                    600: '#1b65f5',
                    700: '#1650e1',
                    800: '#1841b6',
                    900: '#1a3a8f',
                },
                surface: {
                    900: '#0a0e17',
                    800: '#0f1525',
                    700: '#151c30',
                    600: '#1c2540',
                    500: '#243050',
                },
                accent: {
                    green: '#00e676',
                    red: '#ff5252',
                    amber: '#ffab40',
                    cyan: '#18ffff',
                },
            },
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
                mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
            },
        },
    },
    plugins: [],
};
