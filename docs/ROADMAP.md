# Roadmap: Kavak AI Agent

This document describes the roadmap to bring the Kavak AI Agent bot to production.

## MVP Phase (Completed)

**Objective**: Functional bot with basic capabilities

### Implemented Features

- ✅ Car search in catalog with fuzzy matching
- ✅ Financing plan calculation
- ✅ Knowledge base about Kavak
- ✅ WhatsApp integration via Twilio
- ✅ Anti-hallucination verification system
- ✅ REST API with FastAPI
- ✅ Unit and integration tests

### Deliverables

- Functional demo on WhatsApp
- Complete Python code
- Basic documentation
- Regression tests

## Beta Phase (Next Steps)

**Objective**: Improve quality, UX and add advanced features

### Planned Improvements

1. **RAG (Retrieval Augmented Generation)**
   - Implement embeddings for semantic search
   - Vector store for Kavak information
   - Improved information retrieval

2. **UX Improvements**
   - More contextual responses
   - Better multi-turn conversation handling
   - Proactive suggestions

3. **Analytics and Monitoring**
   - Metrics dashboard
   - Conversation tracking
   - Intent and tool usage analysis

4. **Robustness Improvements**
   - More robust error handling
   - Rate limiting
   - Improved input validation

5. **Personalization**
   - Remember user preferences
   - Recommendations based on history

## Production Phase

**Objective**: Scalable, reliable and monitored bot in production

### Infrastructure

1. **Scalability**
   - Cloud deployment (AWS/Azure/GCP)
   - Load balancing
   - Auto-scaling
   - Cache for frequent responses

2. **Monitoring and Observability**
   - Structured logging (ELK, Datadog, etc.)
   - Real-time metrics
   - Automatic alerts
   - Distributed tracing

3. **Security**
   - Webhook authentication
   - Sensitive data encryption
   - Rate limiting per user
   - Input sanitization

4. **Testing and Quality**
   - CI/CD pipeline
   - Automated tests on each commit
   - Load tests
   - A/B testing of prompts

5. **Compliance and Privacy**
   - Personal data handling (LGPD/GDPR)
   - Conversation retention policy
   - Log anonymization

## Evaluation Strategy

### Key Metrics

1. **Conversational Metrics**
   - Resolution rate: % of conversations that reach a recommendation or action
   - Abandonment rate: % of short conversations without useful results
   - Average response time
   - Number of turns per conversation

2. **Quality Metrics**
   - Hallucination rate (detected by verifier)
   - Intent accuracy
   - User satisfaction (if feedback is implemented)

3. **Business Metrics**
   - Number of cars recommended per session
   - Conversions to financing inquiries
   - Tool usage rate

### Offline Evaluation

- **Test set**: 20-30 synthetic conversations covering all use cases
- **Success criteria**:
  - Correct KB information
  - Real cars from catalog (not invented)
  - Correct financing calculations
  - No detected hallucinations

- **Automation**: Scripts that run test conversations and verify outputs

### Online Evaluation

- **Structured logging**: All interactions are logged with metadata
- **Manual sampling**: Weekly review of a subset of conversations
- **LLM-as-a-judge**: Use an external LLM to evaluate quality according to rubric

## Regression Strategy

### Regression Tests

1. **Automated Test Suite**
   - Unit tests for each tool
   - End-to-end integration tests
   - Conversation regression tests (golden tests)

2. **Golden Tests**
   - Fixed set of test prompts
   - Response comparison between versions
   - Accepts wording variations but verifies:
     - Intent doesn't change
     - Key facts are maintained
     - Prices and calculations are identical

3. **Environments**
   - **dev**: Local development
   - **staging**: Candidate version with WhatsApp test number
   - **prod**: Real number and production flow

4. **Release Process**
   - New versions first to `staging`
   - Run full test suite
   - Manual testing in staging
   - If everything passes, promote to production

## Roadmap Questions

### How would you put this in production?

1. **Cloud Infrastructure**
   - Deploy on AWS ECS/Fargate or Azure Container Instances
   - Use API Gateway to handle webhooks
   - Database for context persistence (Redis or DynamoDB)

2. **CI/CD**
   - GitHub Actions or GitLab CI to automate builds
   - Automated tests on each PR
   - Automatic deploy to staging
   - Manual deploy to production with approval

3. **Monitoring**
   - CloudWatch/DataDog for metrics
   - Sentry for error tracking
   - Centralized logs

4. **Scalability**
   - Horizontal scaling based on load
   - Cache for frequent responses
   - Rate limiting per user

### How would you evaluate the agent's performance?

See "Evaluation Strategy" section above.

### How would you test that a new version has no regression?

1. **Automated Tests**
   - Complete suite of unit and integration tests
   - Conversation golden tests
   - Performance tests

2. **Version Comparison**
   - Run golden tests on previous and new version
   - Compare outputs (accepting minor wording variations)
   - Verify that key metrics don't degrade

3. **Staging Environment**
   - Test new version in staging with test users
   - Monitor metrics for 24-48 hours
   - Review logs and problematic conversations

4. **Rollback Plan**
   - Keep previous version available
   - Quick rollback capability if problems are detected
   - Continuous monitoring in first hours post-deploy

## Estimated Timeline

- **MVP**: ✅ Completed (1 week)
- **Beta**: 2-3 additional weeks
- **Production**: 1-2 months from Beta

## Priorities

1. **High**: Monitoring, logging, and regression tests
2. **Medium**: RAG, UX improvements, analytics
3. **Low**: Advanced personalization, A/B testing
