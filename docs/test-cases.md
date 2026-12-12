# BriefReady – Test Cases

## 1. Valid Client Requests

| Test ID | Input | Expected Result |
|---|---|---|
| TC01 | Build an e-commerce website with payment options | Identify e-commerce website and payment options as confirmed requirements |
| TC02 | Create a portfolio website with a contact form | Identify portfolio website and contact form |
| TC03 | Develop a food delivery application | Identify food delivery application as the project type |

## 2. Incomplete Requests

| Test ID | Input | Expected Result |
|---|---|---|
| TC04 | Build a website | Identify missing details such as website purpose and required features |
| TC05 | Create an app quickly | Identify the vague deadline and missing application details |
| TC06 | Make something attractive | Identify the vague word "attractive" and ask about design preferences |

## 3. Empty or Invalid Inputs

| Test ID | Input | Expected Result |
|---|---|---|
| TC07 | Empty input | Display an input validation message |
| TC08 | Only spaces | Reject the request |
| TC09 | Random meaningless text | Ask the user to provide a meaningful project description |

## 4. AI Analysis Validation

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC10 | Check confirmed requirements | Only explicitly stated requirements should be confirmed |
| TC11 | Check missing requirements | Missing details should not be treated as confirmed |
| TC12 | Check vague words | Vague words should be identified correctly |
| TC13 | Check clarification questions | Questions should be relevant to missing or unclear details |
| TC14 | Check suggested deliverables | Suggestions should be clearly separated from confirmed requirements |
| TC15 | Check generated brief | Brief should accurately summarize the client request |

## 5. Frontend Functionality

| Test ID | Test Description | Expected Result |
|---|---|---|
| TC16 | Edit generated brief | User should be able to modify the brief |
| TC17 | Click Copy Brief | Generated or edited brief should be copied |
| TC18 | Submit a new request | New analysis should appear without displaying stale results |

## 6. Test Execution Record

Update this table after running the application.

| Test ID | Actual Result | Status | Bug Details |
|---|---|---|---|
| TC01 | Not tested | Pending | - |
| TC02 | Not tested | Pending | - |
| TC03 | Not tested | Pending | - |
| TC04 | Not tested | Pending | - |
| TC05 | Not tested | Pending | - |
| TC06 | Not tested | Pending | - |
| TC07 | Not tested | Pending | - |
| TC08 | Not tested | Pending | - |
| TC09 | Not tested | Pending | - |
| TC10-TC18 | Not tested | Pending | - |

## 7. Conclusion

These test cases will be used to verify the functionality, accuracy, and reliability of BriefReady. Test results will be updated as development progresses.

### Database Integration Test – Save Client Request and Analysis

**Test Objective:** Verify that a client request and its corresponding AI analysis can be saved successfully in the PostgreSQL database.

**Test Input:**
- Original request: `Test request from BriefReady Python`
- Analysis data:
  - Project name: `Database Integration Test`
  - Feature: `Database storage`

**Expected Result:**
- A new record is created in the `client_requests` table.
- The corresponding analysis is stored in the `analysis_results` table.
- Both records are linked using `request_id`.

**Actual Result:** Both records were successfully saved and retrieved from PostgreSQL.

**Status:** PASS