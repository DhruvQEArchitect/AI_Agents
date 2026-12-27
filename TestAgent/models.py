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


class UnitTestCaseSpec(BaseModel):
    test_name: str = Field(..., description="Descriptive unit test method name")
    scenario_type: str = Field(..., description="happy_path, edge_case, exception, or boundary")
    target_method: str = Field(..., description="Class.method or function under test")


class UnitTestOutput(BaseModel):
    jira_key: str
    target_source_files: list[str] = Field(..., description="Source files inspected")
    test_file_path: str = Field(..., description="Relative path to write the unit test file")
    unit_test_code: str = Field(..., description="Complete, compilable unit test source code")
    test_cases: list[UnitTestCaseSpec] = Field(default_factory=list)
