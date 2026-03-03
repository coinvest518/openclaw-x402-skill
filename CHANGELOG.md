# Changelog

All notable changes to the x402 Bazaar Skill will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-03-03

### Added
- ✨ **x402 v2 Spec Compliance** - Full support for v2 API format
- 🔌 **MCP Integration** - Complete guide for Claude Desktop integration
- 📚 **x402-MCP.md** - Comprehensive MCP server documentation
- 🎯 **Multi-Network Support** - Both EVM (Base) and Solana documented
- 🛡️ **Security Templates** - `.env.example` and `.gitignore` files
- 📊 **GitHub Badges** - Stars, license, Python version, x402 v2 badges
- 📦 **Minimal Dependencies** - Reduced to only 3 required packages

### Changed
- 🔄 **Discovery Response Handling** - Supports both v1 (flat) and v2 (wrapped) formats
- 💰 **Payment Fields** - Uses `maxAmountRequired` (v2) with `amount` (v1) fallback
- 🔑 **MCP Unique Keys** - Proper `(resource_url, tool_name)` for MCP tools
- 📝 **Seller Documentation** - Updated to reference v2 API (`bazaarResourceServerExtension`)
- 🎨 **README Structure** - Enhanced with MCP section and v2 spec details
- 📚 **SKILL.md** - Added MCP integration section and v2 notes

### Technical Details

#### v2 API Format
```json
{
  "x402Version": 2,
  "items": [...],
  "pagination": {...}
}
```

#### Dependencies Reduced
- ❌ Removed: `pandas`, `numpy`, `web3`
- ✅ Kept: `httpx`, `python-dotenv`, `eth-account`
- 🎉 Browse mode: **Zero dependencies**

#### MCP Integration
- TypeScript implementation examples
- Claude Desktop configuration
- Autonomous payment handling
- Multi-network support (EVM + Solana)

---

## [0.9.0] - 2026-02-15 (Pre-release)

### Added
- Initial x402 Bazaar discovery implementation
- Browse-only mode (no wallet needed)
- Basic payment functionality
- Discovery from multiple facilitators

### Known Issues
- Only supported v1 flat list format
- Used deprecated `amount` field
- Missing MCP integration
- More dependencies than needed

---

## Future Roadmap

### v1.1 (Coming Soon)
- [ ] Solana network support in Python client
- [ ] Batch payment optimization
- [ ] Service reputation scoring
- [ ] Cached discovery results
- [ ] Web UI for service browsing

### v1.2
- [ ] Multi-token support (USDT, DAI)
- [ ] Service health monitoring
- [ ] Payment analytics dashboard
- [ ] Custom facilitator configuration
- [ ] Service provider SDK (Python)

### v2.0
- [ ] Cross-chain payments
- [ ] Subscription service support
- [ ] Service composition workflows
- [ ] Agent marketplace integration
- [ ] Enterprise features (invoicing, reporting)

---

[1.0.0]: https://github.com/coinvest518/openclaw-x402-skill/releases/tag/v1.0.0
[0.9.0]: https://github.com/coinvest518/openclaw-x402-skill/releases/tag/v0.9.0
