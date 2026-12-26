from pydantic import BaseModel, Field


class BddSpec(BaseModel):
    jira_key: str = Field(..., description="Normalized Jira key, e.g., PROJ-101")
    feature_filename: str = Field(..., description="Snake_case filename ending in .feature")
    gherkin_content: str = Field(..., description="Pure, valid Gherkin text only")
    tags: list[str] = Field(default_factory=list, description="Tags applied, e.g., ['@PROJ-101', '@smoke']")


class ConductorOutput(BaseModel):
    feature_file_path: str = Field(..., description="Relative path where .feature file should be saved")
    step_def_file_path: str = Field(..., description="Relative path where step definition code should be saved")
    step_def_code: str = Field(..., description="Complete, compilable step definition source code")
    reused_steps: list[str] = Field(default_factory=list, description="Existing step patterns reused")
    new_steps: list[str] = Field(default_factory=list, description="Newly implemented step patterns")
