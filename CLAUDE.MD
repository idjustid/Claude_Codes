# CLAUDE.MD - AI Investor System

## Project Overview

This is an AI-powered investment system featuring 9 parallel AI agents for automated KRX (Korean stock exchange) securities analysis and portfolio generation. The system is built with React 18, TypeScript, and Vite, designed to provide real-time stock analysis and portfolio recommendations for the Korean market (KOSPI/KOSDAQ).

**Repository**: https://github.com/idjustid/Claude_Codes
**Author**: NanoGenie
**License**: MIT

## Project Structure

```
Claude_Codes/
├── README.md                    # Main repository overview
├── CLAUDE.MD                    # This file - Claude development guide
└── ai-investor/                 # Main application directory
    ├── src/
    │   ├── main.tsx            # Application entry point
    │   ├── App.tsx             # Root component
    │   └── AIInvestorSystem.tsx # Main system component with 9 AI agents
    ├── package.json            # Dependencies and scripts
    ├── vite.config.ts          # Vite configuration
    ├── tsconfig.json           # TypeScript configuration
    └── README.md               # Detailed project documentation
```

## Core Components

### 9 AI Agents

The system orchestrates 9 specialized AI agents that work in parallel:

1. **Sector Researcher** - Discovers promising companies from KRX
2. **Ticker Screener** - Validates KRX trading availability
3. **Financial Analyst** - Collects financial statements from KRX
4. **Valuation Analyst** - Multi-factor evaluation scoring
5. **Institutional Investment Analyst** - Tracks institutional investor flows
6. **Risk Analyst** - Builds correlation metrics
7. **Position Allocator** - Determines position sizes using Kelly criterion
8. **Trading Planner** - Generates KRX buy/sell orders
9. **Rebalancing Agent** - Reviews portfolio and suggests rebalancing

## Technology Stack

- **Frontend**: React 18 with TypeScript
- **Build Tool**: Vite 5.x
- **UI Components**: Lucide React for icons
- **Styling**: Tailwind CSS (inline styles)
- **AI Engine**: Claude API (Anthropic)
- **Package Manager**: npm or yarn

## Development Guidelines

### Getting Started

```bash
# Navigate to the ai-investor directory
cd ai-investor

# Install dependencies
npm install

# Start development server
npm run dev
# Server runs on http://localhost:5173

# Build for production
npm run build

# Preview production build
npm run preview

# Run linter
npm run lint
```

### Code Style & Best Practices

1. **TypeScript First**: All components should be written in TypeScript with proper type definitions
2. **React 18 Features**: Utilize modern React patterns (hooks, functional components)
3. **Component Organization**: Keep components focused and single-purpose
4. **Error Handling**: Implement proper error boundaries and user feedback
5. **Korean Market Focus**: All stock analysis should target KRX (KOSPI/KOSDAQ)
6. **Parallel Processing**: Maintain the parallel execution model for all 9 agents

### Important Considerations

- **Korean Language**: The UI and documentation contain Korean text (한글). Preserve Korean content when making updates.
- **Financial Data Sources**: The system integrates with:
  - yfinance
  - Google Finance
  - Naver Finance
  - Daum Finance
  - DART (Korean electronic disclosure system)
- **Real-time Updates**: The system should provide live analysis progress from all agents
- **Responsive UI**: Ensure all components are mobile-friendly

## Testing & Validation

### Before Committing

1. Run the linter: `npm run lint`
2. Build the project: `npm run build`
3. Test the development server: `npm run dev`
4. Verify all 9 agents are functioning correctly
5. Check Korean text rendering and formatting
6. Validate TypeScript compilation with no errors

### Manual Testing Checklist

- [ ] Initial investment amount input works
- [ ] "포트폴리오 생성" (Generate Portfolio) button triggers analysis
- [ ] All 9 agents execute in parallel
- [ ] Progress indicators show real-time status
- [ ] Results display properly with Korean formatting
- [ ] Error states are handled gracefully

## Common Tasks

### Adding a New Agent

1. Define the agent type in the main system component
2. Implement the agent logic following the existing pattern
3. Add UI elements to display agent status and results
4. Update parallel execution orchestration
5. Test integration with other agents

### Updating Dependencies

```bash
cd ai-investor
npm update
npm audit fix  # Fix security vulnerabilities
```

### Modifying UI Components

- Components use inline Tailwind CSS classes
- Lucide React provides the icon system
- Maintain the existing color scheme and layout patterns

## Git Workflow

### Branch Strategy

- **Development Branch**: `claude/update-claude-md-cIPVw`
- Always develop on the designated Claude branch
- Commit with clear, descriptive messages in English
- Push changes when complete using: `git push -u origin <branch-name>`

### Commit Message Format

```
<type>: <subject>

<body (optional)>
```

Types: feat, fix, docs, style, refactor, test, chore

Example:
```
feat: add new risk analysis visualization

Implemented chart component to display correlation metrics
from the Risk Analyst agent with interactive tooltips
```

## Environment & Configuration

### Required Environment

- Node.js 18.0 or higher
- npm or yarn
- Modern browser with ES6+ support

### API Configuration

If Claude API integration requires configuration:
1. Add environment variables to `.env` file
2. Never commit API keys or secrets
3. Use `.env.example` for documentation

## Troubleshooting

### Common Issues

**Build Failures**
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Clear Vite cache: `rm -rf node_modules/.vite`

**TypeScript Errors**
- Check tsconfig.json settings
- Verify all type definitions are installed
- Run `npm run build` to see full error output

**Development Server Issues**
- Check port 5173 availability
- Clear browser cache
- Restart the dev server

## Security & Compliance

⚠️ **Disclaimer**: This system is for educational and research purposes only. Users should consult professional financial advisors before making real investment decisions. Past performance does not guarantee future returns.

### Security Practices

- Never commit API keys or credentials
- Validate all user inputs
- Sanitize data from external sources
- Follow OWASP security guidelines
- Keep dependencies updated

## Additional Resources

- [React Documentation](https://react.dev/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Vite Guide](https://vitejs.dev/guide/)
- [KRX Official Website](http://www.krx.co.kr/)
- [DART System](https://dart.fss.or.kr/)

## Contact & Contribution

Issues and pull requests are always welcome!

For questions or suggestions, please open an issue on GitHub.

---

**Built with ❤️ using Claude AI**

*Last updated: 2026-02-04*
