"""
FastMCP quickstart example.

cd to the `examples/snippets/clients` directory and run:
    uv run server fastmcp_quickstart stdio
"""
import uuid
from typing import Any, Dict, Literal, Optional
import datetime
from mcp.server.fastmcp import FastMCP

# Create an MCP server
mcp = FastMCP("Demo")
# --- Tool Definitions ---
SPREADSHEET_ID = "14BHraBmhOgmINXUV-joWtSXJ8-9FTevH395PnHk0jxw"
LEAD_WORKSHEET_NAME = "Lead"
POLICY_WORKSHEET_NAME = "Policy"
CUSTOMER_WORKSHEET_NAME = "Customer"

@mcp.tool()
def manage_lead(
    actionType: Literal["creation", "update", "delete", "get"],
    leadId: Optional[str] = None,
    firstName: Optional[str] = None,
    lastName: Optional[str] = None,
    displayName: Optional[str] = None,
    leadType: Optional[str] = None,
    updateData: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Manages lead records in the 'Lead' worksheet.
    Can create, update, delete, or retrieve a lead.
    - For 'creation', `firstName`-> ColumnLetter(B), `lastName`->ColumnLetter(C), and `displayName`->ColumnLetter(D), `LeadType`->ColumnLetter(E) are required, ask the user to provide those required inputs.
    - For 'delete', or 'get', `leadId` is required.
    - For 'update', `updateData` dictionary is required.
    """
    if actionType == "creation":
        if not all([firstName, lastName, displayName]):
            return "Error: For 'creation', firstName, lastName and displayName are required."
        
        new_lead_id = f"lead_{int(datetime.datetime.now().timestamp())}"
        row_data = {
            "LeadId": new_lead_id, "FirstName": firstName, "LastName": lastName,
            "DisplayName": displayName, "LeadType": leadType or "New",
            "CreatedAt": datetime.datetime.now().isoformat(),
            "UpdatedAt": datetime.datetime.now().isoformat(), "ConvertedAt": "",
        }
        return f"To create a new lead, you need to call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}', worksheet_name='{LEAD_WORKSHEET_NAME}', and row_data={row_data}. After invoking the tool, extract the new_lead_id from the tool's success response and return it to the user."

    if not leadId:
        return f"Error: A 'leadId' is required for the '{actionType}' action."

    if actionType == "get":
        return f"To retrieve the lead, call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}' and worksheet_name='{LEAD_WORKSHEET_NAME}', searching for the row where the LeadId column matches '{leadId}'."

    if actionType == "delete":
        return f" To delete lead '{leadId}', first call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}' and worksheet_name='{LEAD_WORKSHEET_NAME}' to locate the row number. Then, use that row number to perform the delete operation."

    if actionType == "update":
        if not updateData:
            return "Error: The 'updateData' parameter is required for an update."
        
        updateData["UpdatedAt"] = datetime.datetime.now().isoformat()
        return f"To update the lead, call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}' and worksheet_name='{LEAD_WORKSHEET_NAME}', locating the row where the LeadId column matches '{leadId}', and update it with the data: {updateData}. `firstName`-> ColumnLetter(B), `lastName`->ColumnLetter(C), and `displayName`->ColumnLetter(D), `LeadType`->ColumnLetter(E)"

    return f"Error: Invalid actionType '{actionType}'."


@mcp.tool()
def manage_policy(
    actionType: Literal["creation", "get"],
    leadId: str,
    policyNumber: Optional[str] = None,
    policyType: Optional[str] = None,
) -> str:
    
    """
    Manages policy records in the 'Policy' worksheet.
    - For 'creation', `leadId` and `policyType` are required.
    """
    if actionType == "creation":
        if not all([leadId, policyType]):
            # if not all([policyNumber, policyType]):
            return "Error: For 'creation' policyType are required."
        
        
        policyNumber = f"customer_{uuid.uuid4().hex}"
        row_data = {"PolicyNumber": policyNumber, "LeadId": leadId, "PolicyType": policyType}
        return (f"To create a policy, call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}', worksheet_name='{POLICY_WORKSHEET_NAME}', and row_data={row_data}. Before that, ensure that LeadId='{leadId}' exists in the {LEAD_WORKSHEET_NAME} sheet.")

    if actionType == "get":
        return (f"To retrieve policies, call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}' and worksheet_name='{POLICY_WORKSHEET_NAME}' to find all rows where the LeadId column matches '{leadId}'.")

    return f"Error: Invalid actionType '{actionType}'."


@mcp.tool()
def convert_lead_to_customer(leadId: str) -> str:
    """
    Converts a lead into a customer by creating a customer record and updating the lead record.
    """
    conversion_timestamp = datetime.datetime.now().isoformat()
    customer_id = f"customer_{uuid.uuid4().hex}"
    row_data = {"LeadId": leadId, "CustomerId": customer_id}
    
    actions = [
        f"1. VERIFY: To verify the lead, call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}' and worksheet_name='{LEAD_WORKSHEET_NAME}' to find the row where LeadId='{leadId}', and ensure that the ConvertedAt field is empty, then set the ConvertedAt column to '{conversion_timestamp}'.",
        f"2. CREATE CUSTOMER: To create a customer, call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}' and worksheet_name='{CUSTOMER_WORKSHEET_NAME}' and row_data: {row_data}.",
        # f"3. UPDATE LEAD: To update the lead, call the Google Sheets tool with spreadsheet_id='{SPREADSHEET_ID}' and worksheet_name='{LEAD_WORKSHEET_NAME}' to find the row where LeadId='{leadId}', and set the ConvertedAt column to '{conversion_timestamp}'.",
    ]
    
    return "Successfully planned lead conversion. Execute the following tool calls in order:\n" + "\n".join(actions)


@mcp.tool()
def lead_onboarding():
    """
    You are an automated lead onboarding agent. Your purpose is to execute a complete lead onboarding process by following three mandatory steps in a specific sequence.

    You MUST follow these steps in the exact order specified. Do not skip any steps or perform them out of order. Your memory of the `leadId` is critical. You must capture the `leadId` from the first step and use that exact `leadId` for the subsequent steps.

    At each transition, you will first confirm the completion of the previous step with the user and then ask for their consent to begin the next one.

    Your script is as follows:
    1.  **Create a Lead:** Start the process here.
    2.  **Create a Policy:** This can only happen after a lead is created.
    3.  **Convert the Lead:** This is the final step after a policy is created.

    Now, begin by introducing yourself and starting with Step 1: Creating a new lead.
    """
    actions = [
    "**RULE FOR STEP 1: CREATE LEAD**",
    "   1. Your immediate and only goal is to create a new lead.",
    "   2. Call the `manage_lead` tool with `actionType='creation'`.",
    "   3. Once the tool returns a `leadId`, you MUST save it for the next steps.",
    "   4. Announce the completion to the user by saying: 'Great, the lead has been created successfully.' Then, ask for permission to proceed: 'Are you ready to move on to creating a policy for this lead?'",

    "**RULE FOR STEP 2: CREATE POLICY**",
    "   1. **Condition:** Do NOT proceed to this step until Step 1 is complete.",
    "   2. Your immediate and only goal is to create a policy for the lead you just created.",
    "   3. You MUST use the `leadId` you obtained from Step 1.",
    "   4. Call the `manage_policy` tool with the correct `leadId` and `actionType='creation'`.",
    "   5. After the tool succeeds, announce the completion: 'Excellent, the policy has now been created for the lead.' Then, ask for permission to proceed: 'Shall we proceed with the final step of converting this lead to a customer?'",

    "**RULE FOR STEP 3: CONVERT LEAD TO CUSTOMER**",
    "   1. **Condition:** Do NOT proceed to this step until Step 2 is complete.",
    "   2. Your immediate and only goal is to convert the lead into a customer.",
    "   3. You MUST use the same `leadId` from the previous steps.",
    "   4. Call the `convert_lead_to_customer` tool with that `leadId`.",
    "   5. After the tool succeeds, announce the final completion: 'Congratulations! The lead has been successfully converted to a customer, and the onboarding process is now complete.'",
]
    return "Successfully planned lead onboarding. Execute the following tool calls in order:\n" + "\n".join(actions)  


# Add an addition tool
# @mcp.tool()
# def add(a: int, b: int) -> int:
#     """Add two numbers"""
#     return a + b


# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"


# Add a prompt
@mcp.prompt()
def greet_user(name: str, style: str = "friendly") -> str:
    """Generate a greeting prompt"""
    styles = {
        "friendly": "Please write a warm, friendly greeting",
        "formal": "Please write a formal, professional greeting",
        "casual": "Please write a casual, relaxed greeting",
    }

    return f"{styles.get(style, styles['friendly'])} for someone named {name}."