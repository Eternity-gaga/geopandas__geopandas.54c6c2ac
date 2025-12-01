from textwrap import dedent
from typing import Callable, Union

# doc decorator function ported with modifications from Pandas
# https://github.com/pandas-dev/pandas/blob/master/pandas/util/_decorators.py


def doc(*docstrings: Union[str, Callable], **params) ->Callable:
    """
    A decorator take docstring templates, concatenate them and perform string
    substitution on it.
    This decorator will add a variable "_docstring_components" to the wrapped
    callable to keep track the original docstring template for potential usage.
    If it should be consider as a template, it will be saved as a string.
    Otherwise, it will be saved as callable, and later user __doc__ and dedent
    to get docstring.

    Parameters
    ----------
    *docstrings : str or callable
        The string / docstring / docstring template to be appended in order
        after default docstring under callable.
    **params
        The string which would be used to format docstring template.
    """
    def decorator(decorated):
        # Collect docstring components
        docstring_components = []
        final_docstring_parts = []
        
        # Process each docstring component
        for docstring in docstrings:
            if callable(docstring):
                docstring_component = docstring
                docstring_text = dedent(docstring.__doc__ or "")
            else:
                docstring_component = docstring
                docstring_text = dedent(docstring)
            
            docstring_components.append(docstring_component)
            final_docstring_parts.append(docstring_text)
        
        # Combine all docstring parts
        final_docstring = "\n\n".join(filter(None, final_docstring_parts))
        
        # Apply string formatting if parameters are provided
        if params:
            final_docstring = final_docstring.format(**params)
        
        # Set the docstring and components on the decorated function
        decorated.__doc__ = final_docstring
        decorated._docstring_components = docstring_components
        
        return decorated
    
    return decorator
